import os
from datetime import datetime, date
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, send_file, abort, current_app)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import (
    Requisition, RequisitionItem, RequisitionItemStaff, RequisitionAllocation,
    Division, OperatorType, EstevaCompany, Shift
)
from collections import defaultdict
from app.utils.email_service import (
    notify_internal_supervisor, notify_estiva_supervisor,
    notify_requisitor_changes, notify_validator, notify_reconciler
)
from app.utils.pdf_generator import generate_requisition_pdf
from app.utils.audit import log_action

req_bp = Blueprint('req', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'doc', 'docx'}


def _allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_ref_number():
    today_str = datetime.now().strftime('%Y%m%d')
    prefix = f'REQ{today_str}'
    last_req = Requisition.query.filter(
        Requisition.ref_number.like(f'{prefix}%')
    ).order_by(Requisition.id.desc()).first()
    if last_req:
        try:
            next_num = int(last_req.ref_number[-3:]) + 1
        except (ValueError, IndexError):
            next_num = 1
    else:
        next_num = 1
    return f'{prefix}{next_num:03d}'


def can_access_req(req):
    if current_user.is_admin():
        return True
    if req.created_by_id == current_user.id:
        return True
    if current_user.can_approve_internal() or current_user.can_allocate():
        return True
    if current_user.can_validate() or current_user.can_reconcile():
        return True
    if current_user.can_hse_upload():
        return True
    # Visualizador can view any requisition (read-only)
    if current_user.can_view_only():
        return True
    return False


# ─── Dashboard ─────────────────────────────────────────────────────────────

@req_bp.route('/')
@login_required
def dashboard():
    total = Requisition.query.count()
    pending = Requisition.query.filter(
        Requisition.status.in_(['submitted', 'changes_requested'])
    ).count()
    allocated = Requisition.query.filter_by(status='approved_internal').count()
    validated = Requisition.query.filter_by(status='validated').count()
    reconciled = Requisition.query.filter_by(status='reconciled').count()
    hse_pending = Requisition.query.filter_by(status='hse_pending').count()
    reconciliation_pending = Requisition.query.filter_by(status='reconciliation_pending').count()

    recent = Requisition.query.order_by(Requisition.created_at.desc()).limit(10).all()

    action_items = []
    if current_user.can_approve_internal():
        action_items += Requisition.query.filter_by(status='submitted').order_by(Requisition.created_at.desc()).limit(5).all()
    if current_user.can_hse_upload():
        action_items += Requisition.query.filter_by(status='hse_pending').order_by(Requisition.created_at.desc()).limit(5).all()
    if current_user.can_reconcile():
        action_items += Requisition.query.filter_by(status='reconciliation_pending').order_by(Requisition.created_at.desc()).limit(5).all()
    # Requester sees their own validated-needing and changes-requested
    if current_user.can_create_requisition():
        action_items += Requisition.query.filter(
            Requisition.created_by_id == current_user.id,
            Requisition.status.in_(['changes_requested', 'approved_internal'])
        ).order_by(Requisition.created_at.desc()).limit(5).all()

    seen = set()
    unique_actions = []
    for item in action_items:
        if item.id not in seen:
            seen.add(item.id)
            unique_actions.append(item)

    # ── Allocation matrix: company × operator_type ──────────────────────────
    companies = EstevaCompany.query.filter_by(active=True).order_by(EstevaCompany.name).all()
    operator_types = OperatorType.query.filter_by(active=True).order_by(OperatorType.sort_order).all()

    # alloc_matrix[company_id][operator_type_id] = total quantity
    alloc_matrix = defaultdict(lambda: defaultdict(int))
    company_totals = defaultdict(int)
    optype_totals = defaultdict(int)
    grand_total = 0

    all_allocations = RequisitionAllocation.query.all()
    for alloc in all_allocations:
        co_id = alloc.esteva_company_id
        qty = alloc.quantity or 0
        # operator_type_id comes from the parent staff_line
        ot_id = alloc.staff_line.operator_type_id if alloc.staff_line else None
        if co_id and ot_id and qty:
            alloc_matrix[co_id][ot_id] += qty
            company_totals[co_id] += qty
            optype_totals[ot_id] += qty
            grand_total += qty

    return render_template('requisitions/dashboard.html',
                           total=total, pending=pending,
                           allocated=allocated, validated=validated,
                           reconciled=reconciled,
                           hse_pending=hse_pending,
                           reconciliation_pending=reconciliation_pending,
                           recent=recent, action_items=unique_actions,
                           companies=companies, operator_types=operator_types,
                           alloc_matrix=alloc_matrix, company_totals=company_totals,
                           optype_totals=optype_totals, grand_total=grand_total)


# ─── List ──────────────────────────────────────────────────────────────────

@req_bp.route('/requisitions')
@login_required
def list_requisitions():
    status_filter = request.args.get('status', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')

    query = Requisition.query
    if not current_user.is_admin():
        # Visualizador sees all (read-only); requisitor sees only their own unless they also have other roles
        if current_user.can_view_only():
            pass  # see all requisitions
        elif current_user.can_create_requisition() and not (
            current_user.can_approve_internal() or current_user.can_allocate()
            or current_user.can_validate() or current_user.can_reconcile()
        ):
            query = query.filter_by(created_by_id=current_user.id)

    if status_filter:
        query = query.filter_by(status=status_filter)
    if date_from:
        try:
            query = query.filter(Requisition.requisition_date >= datetime.strptime(date_from, '%Y-%m-%d').date())
        except ValueError:
            pass
    if date_to:
        try:
            query = query.filter(Requisition.requisition_date <= datetime.strptime(date_to, '%Y-%m-%d').date())
        except ValueError:
            pass

    requisitions = query.order_by(Requisition.created_at.desc()).all()
    return render_template('requisitions/list.html', requisitions=requisitions,
                           status_filter=status_filter, date_from=date_from, date_to=date_to)


# ─── New ───────────────────────────────────────────────────────────────────

@req_bp.route('/requisitions/new', methods=['GET', 'POST'])
@login_required
def new_requisition():
    if not current_user.can_create_requisition():
        flash('Não tem permissão para criar requisições.', 'danger')
        return redirect(url_for('req.dashboard'))

    divisions = Division.query.filter_by(active=True).order_by(Division.department_id.nullslast(), Division.name).all()
    operator_types = OperatorType.query.filter_by(active=True).order_by(OperatorType.sort_order).all()
    shifts = Shift.query.filter_by(active=True).all()

    if request.method == 'POST':
        req_date_str = request.form.get('requisition_date', '')
        shift_id = request.form.get('shift_id') or None
        try:
            req_date = datetime.strptime(req_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Data de requisição inválida.', 'danger')
            return render_template('requisitions/new.html', divisions=divisions,
                                   operator_types=operator_types, shifts=shifts, today=date.today().isoformat())

        ref_number = generate_ref_number()
        requisition = Requisition(
            ref_number=ref_number,
            created_by_id=current_user.id,
            requisition_date=req_date,
            shift_id=shift_id,
            status='submitted'
        )
        db.session.add(requisition)
        db.session.flush()

        for division in divisions:
            div_key = f'div_{division.id}'
            if not request.form.get(f'{div_key}_enabled'):
                continue

            item = RequisitionItem(requisition_id=requisition.id, division_id=division.id)
            bookings_raw = request.form.get(f'{div_key}_bookings', '')
            if bookings_raw:
                item.set_bookings([b.strip() for b in bookings_raw.split(',') if b.strip()])
            item.notes = request.form.get(f'{div_key}_notes', '')
            db.session.add(item)
            db.session.flush()

            for ot in operator_types:
                qty_key = f'{div_key}_ot_{ot.id}'
                qty = int(request.form.get(qty_key, 0) or 0)
                if qty > 0:
                    db.session.add(RequisitionItemStaff(
                        item_id=item.id,
                        operator_type_id=ot.id,
                        requested_qty=qty
                    ))

        db.session.commit()

        log_action(
            action='req.submit',
            category='requisicao',
            description=f'Requisição "{ref_number}" criada e submetida.',
            target_type='Requisition', target_id=requisition.id, target_ref=ref_number
        )

        try:
            notify_internal_supervisor(requisition)
        except Exception:
            pass

        flash(f'Requisição {ref_number} criada com sucesso!', 'success')
        return redirect(url_for('req.view_requisition', req_id=requisition.id))

    return render_template('requisitions/new.html', divisions=divisions,
                           operator_types=operator_types, shifts=shifts,
                           today=date.today().isoformat())


# ─── View ──────────────────────────────────────────────────────────────────

@req_bp.route('/requisitions/<int:req_id>')
@login_required
def view_requisition(req_id):
    requisition = Requisition.query.get_or_404(req_id)
    if not can_access_req(requisition):
        abort(403)
    companies = EstevaCompany.query.filter_by(active=True).all()
    return render_template('requisitions/view.html', requisition=requisition,
                           companies=companies)


# ─── Approve + Allocate (combined step, done by approver) ──────────────────

@req_bp.route('/requisitions/<int:req_id>/approve-internal', methods=['POST'])
@login_required
def approve_internal(req_id):
    if not current_user.can_approve_internal():
        abort(403)

    requisition = Requisition.query.get_or_404(req_id)

    # Self-approval prevention
    if requisition.created_by_id == current_user.id:
        flash('Não pode aprovar uma requisição que criou.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    if requisition.status != 'submitted':
        flash('Esta requisição não está no estado correto para aprovação.', 'warning')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    action = request.form.get('action')
    notes = request.form.get('notes', '')

    if action == 'approve':
        # Validate and save allocations.
        # Template sends: sl_{sl_id}_company[] and sl_{sl_id}_qty[] as parallel arrays.
        alloc_errors = []
        for item in requisition.items:
            for sl in item.staff_lines:
                if sl.requested_qty == 0:
                    continue
                RequisitionAllocation.query.filter_by(staff_line_id=sl.id).delete()
                co_ids = request.form.getlist(f'sl_{sl.id}_company[]')
                qtys   = request.form.getlist(f'sl_{sl.id}_qty[]')
                total_alloc = 0
                for co_id_str, qty_str in zip(co_ids, qtys):
                    co_id = int(co_id_str) if co_id_str else None
                    qty   = int(qty_str or 0)
                    if co_id and qty > 0:
                        total_alloc += qty
                        db.session.add(RequisitionAllocation(
                            staff_line_id=sl.id,
                            esteva_company_id=co_id,
                            quantity=qty
                        ))
                if total_alloc != sl.requested_qty:
                    alloc_errors.append(
                        f'"{sl.operator_type.name}" ({item.division.name}): '
                        f'alocado {total_alloc}, solicitado {sl.requested_qty}'
                    )
        if alloc_errors:
            db.session.rollback()
            flash('A alocação não corresponde ao pedido: ' + ' | '.join(alloc_errors), 'danger')
            return redirect(url_for('req.view_requisition', req_id=req_id))

        requisition.status = 'approved_internal'
        requisition.approved_by_internal_id = current_user.id
        requisition.approved_internal_at = datetime.utcnow()
        requisition.internal_notes = notes
        db.session.commit()
        log_action(
            action='req.approve',
            category='requisicao',
            description=f'Requisição "{requisition.ref_number}" aprovada e alocação registada.',
            target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
        )
        try:
            notify_validator(requisition)
        except Exception:
            pass
        flash('Requisição aprovada e alocação registada com sucesso.', 'success')

    elif action == 'request_changes':
        requisition.status = 'changes_requested'
        requisition.changes_notes = notes
        db.session.commit()
        log_action(
            action='req.request_changes',
            category='requisicao',
            description=f'Alterações solicitadas na requisição "{requisition.ref_number}".',
            target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
        )
        try:
            notify_requisitor_changes(requisition)
        except Exception:
            pass
        flash('Alterações solicitadas ao requisitor.', 'warning')

    return redirect(url_for('req.view_requisition', req_id=req_id))


# ─── Validate (by requester — confirms reception + uploads document) ────────

@req_bp.route('/requisitions/<int:req_id>/validate', methods=['POST'])
@login_required
def validate_req(req_id):
    requisition = Requisition.query.get_or_404(req_id)

    # Only the original creator can validate — confirms they received what they requested
    if requisition.created_by_id != current_user.id:
        flash('Apenas quem submeteu a requisição pode confirmar a recepção.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    if requisition.status != 'approved_internal':
        flash('Esta requisição não está no estado correto para validação.', 'warning')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    action = request.form.get('action')
    notes = request.form.get('notes', '')

    # Handle file upload (form field name: validation_doc)
    doc_path = None
    if 'validation_doc' in request.files:
        file = request.files['validation_doc']
        if file and file.filename and _allowed_file(file.filename):
            filename = secure_filename(f'{req_id}_{datetime.now().strftime("%Y%m%d%H%M%S")}_{file.filename}')
            upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            file.save(os.path.join(upload_dir, filename))
            doc_path = filename

    if action == 'validate':
        requisition.status = 'hse_pending'
        requisition.validated_by_id = current_user.id
        requisition.validated_at = datetime.utcnow()
        requisition.validation_notes = notes
        if doc_path:
            requisition.validation_document_path = doc_path
        db.session.commit()
        log_action(
            action='req.validate',
            category='requisicao',
            description=f'Requisição "{requisition.ref_number}" validada (recepção confirmada). Aguarda upload HSE.',
            target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
        )
        flash('Recepção confirmada. Requisição aguarda upload da lista HSE.', 'success')

    elif action == 'reject':
        requisition.status = 'rejected'
        requisition.validated_by_id = current_user.id
        requisition.validated_at = datetime.utcnow()
        requisition.validation_notes = notes
        if doc_path:
            requisition.validation_document_path = doc_path
        db.session.commit()
        log_action(
            action='req.reject',
            category='requisicao',
            description=f'Requisição "{requisition.ref_number}" rejeitada.',
            target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
        )
        flash('Requisição rejeitada.', 'danger')

    return redirect(url_for('req.view_requisition', req_id=req_id))


# ─── Reconcile ─────────────────────────────────────────────────────────────

@req_bp.route('/requisitions/<int:req_id>/reconcile', methods=['POST'])
@login_required
def reconcile(req_id):
    if not current_user.can_reconcile():
        abort(403)

    requisition = Requisition.query.get_or_404(req_id)
    if requisition.status != 'reconciliation_pending':
        flash('Esta requisição não está no estado correto para reconciliação.', 'warning')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    # Separation of duties: who created, approved/allocated, validated or did HSE upload cannot reconcile
    if requisition.created_by_id == current_user.id:
        flash('Quem criou a requisição não pode reconciliá-la.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))
    if requisition.approved_by_internal_id == current_user.id:
        flash('Quem aprovou/alocou a requisição não pode reconciliá-la.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))
    if requisition.validated_by_id == current_user.id:
        flash('Quem validou a requisição não pode reconciliá-la.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))
    if requisition.hse_uploaded_by_id == current_user.id:
        flash('Quem fez o upload HSE não pode reconciliar a requisição.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    notes = request.form.get('notes', '')
    requisition.status = 'reconciled'
    requisition.reconciled_by_id = current_user.id
    requisition.reconciled_at = datetime.utcnow()
    requisition.reconciliation_notes = notes
    db.session.commit()
    log_action(
        action='req.reconcile',
        category='requisicao',
        description=f'Requisição "{requisition.ref_number}" reconciliada.',
        target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
    )
    flash('Reconciliação confirmada com sucesso.', 'success')
    return redirect(url_for('req.view_requisition', req_id=req_id))


# ─── HSE Upload (lista de registo de entrada na MICD) ───────────────────────

@req_bp.route('/requisitions/<int:req_id>/hse-upload', methods=['POST'])
@login_required
def hse_upload(req_id):
    if not current_user.can_hse_upload():
        abort(403)

    requisition = Requisition.query.get_or_404(req_id)
    if requisition.status != 'hse_pending':
        flash('Esta requisição não está no estado correto para o upload HSE. Aguarda validação pelo requisitor.', 'warning')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    # Separation of duties: HSE rep cannot be creator, approver or validator
    if requisition.created_by_id == current_user.id:
        flash('Quem criou a requisição não pode fazer o upload HSE.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))
    if requisition.approved_by_internal_id == current_user.id:
        flash('Quem aprovou/alocou a requisição não pode fazer o upload HSE.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))
    if requisition.validated_by_id == current_user.id:
        flash('Quem validou a requisição não pode fazer o upload HSE.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    notes = request.form.get('notes', '')

    # Handle file upload (form field name: hse_doc)
    doc_path = None
    if 'hse_doc' in request.files:
        file = request.files['hse_doc']
        if file and file.filename and _allowed_file(file.filename):
            filename = secure_filename(f'hse_{req_id}_{datetime.now().strftime("%Y%m%d%H%M%S")}_{file.filename}')
            upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            file.save(os.path.join(upload_dir, filename))
            doc_path = filename

    if not doc_path:
        flash('O documento HSE é obrigatório. Por favor selecione um ficheiro.', 'danger')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    requisition.status = 'reconciliation_pending'  # after HSE upload → awaits reconciliation
    requisition.hse_uploaded_by_id = current_user.id
    requisition.hse_uploaded_at = datetime.utcnow()
    requisition.hse_notes = notes
    requisition.hse_document_path = doc_path
    db.session.commit()

    log_action(
        action='req.hse_upload',
        category='requisicao',
        description=f'Lista HSE de entrada na MICD carregada para requisição "{requisition.ref_number}". Aguarda reconciliação.',
        target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
    )
    flash('Lista HSE carregada com sucesso. Requisição pronta para reconciliação.', 'success')
    return redirect(url_for('req.view_requisition', req_id=req_id))


# ─── Download HSE document ─────────────────────────────────────────────────

@req_bp.route('/requisitions/<int:req_id>/hse-doc')
@login_required
def download_hse_doc(req_id):
    requisition = Requisition.query.get_or_404(req_id)
    if not can_access_req(requisition):
        abort(403)
    if not requisition.hse_document_path:
        abort(404)
    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
    return send_file(
        os.path.join(upload_dir, requisition.hse_document_path),
        as_attachment=True,
        download_name=requisition.hse_document_path
    )


# ─── PDF ───────────────────────────────────────────────────────────────────

@req_bp.route('/requisitions/<int:req_id>/pdf')
@login_required
def download_pdf(req_id):
    requisition = Requisition.query.get_or_404(req_id)
    if not can_access_req(requisition):
        abort(403)

    # Optional: filter PDF to a single esteva company
    company_id = request.args.get('company_id', type=int)
    company_filter = None
    if company_id:
        company_filter = EstevaCompany.query.get(company_id)

    pdf_buffer = generate_requisition_pdf(requisition, company_filter=company_filter)

    if company_filter:
        filename = f'{requisition.ref_number}_{company_filter.name}.pdf'
    else:
        filename = f'{requisition.ref_number}.pdf'

    return send_file(pdf_buffer, as_attachment=True,
                     download_name=filename,
                     mimetype='application/pdf')


# ─── Download validation document ─────────────────────────────────────────

@req_bp.route('/requisitions/<int:req_id>/validation-doc')
@login_required
def download_validation_doc(req_id):
    requisition = Requisition.query.get_or_404(req_id)
    if not can_access_req(requisition):
        abort(403)
    if not requisition.validation_document_path:
        abort(404)
    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
    return send_file(
        os.path.join(upload_dir, requisition.validation_document_path),
        as_attachment=True,
        download_name=requisition.validation_document_path
    )


# ─── Resubmit ──────────────────────────────────────────────────────────────

@req_bp.route('/requisitions/<int:req_id>/resubmit', methods=['POST'])
@login_required
def resubmit(req_id):
    requisition = Requisition.query.get_or_404(req_id)
    if requisition.created_by_id != current_user.id and not current_user.is_admin():
        abort(403)
    if requisition.status != 'changes_requested':
        flash('Esta requisição não pode ser resubmetida.', 'warning')
        return redirect(url_for('req.view_requisition', req_id=req_id))

    requisition.status = 'submitted'
    requisition.changes_notes = None
    db.session.commit()
    log_action(
        action='req.resubmit',
        category='requisicao',
        description=f'Requisição "{requisition.ref_number}" resubmetida após pedido de alterações.',
        target_type='Requisition', target_id=requisition.id, target_ref=requisition.ref_number
    )
    try:
        notify_internal_supervisor(requisition)
    except Exception:
        pass
    flash('Requisição resubmetida com sucesso.', 'success')
    return redirect(url_for('req.view_requisition', req_id=req_id))
