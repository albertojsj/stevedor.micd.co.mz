from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import (
    User, Division, Department, StaffMember,
    OperatorType, EstevaCompany, Shift, Permission,
    PERMISSION_ACTIONS, ROLE_DEFAULT_PERMS, ROLES_CONFIG
)
from app.utils.audit import log_action

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not current_user.is_admin():
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/')
@login_required
@admin_required
def index():
    return render_template('admin/index.html',
                           user_count=User.query.count(),
                           role_count=len(ROLES_CONFIG),
                           division_count=Division.query.count(),
                           staff_count=StaffMember.query.count(),
                           department_count=Department.query.count(),
                           operator_type_count=OperatorType.query.count(),
                           esteva_company_count=EstevaCompany.query.count(),
                           shift_count=Shift.query.count())


# ─── Users ─────────────────────────────────────────────────────────────────

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.name).all()
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/users/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_user():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        role = request.form.get('role', '')
        department = request.form.get('department', '').strip()
        password = request.form.get('password', '')
        if not name or not email or not role or not password:
            flash('Preencha todos os campos obrigatórios.', 'danger')
            return render_template('admin/user_form.html', action='new', user=None)
        if User.query.filter_by(email=email).first():
            flash('Já existe um utilizador com este email.', 'danger')
            return render_template('admin/user_form.html', action='new', user=None)
        user = User(name=name, email=email, role=role, department=department, active=True)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        log_action(
            action='admin.user.create',
            category='utilizador',
            description=f'Utilizador "{name}" ({email}) criado com role "{role}".',
            target_type='User', target_id=user.id, target_ref=email
        )
        flash(f'Utilizador {name} criado com sucesso.', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', action='new', user=None)


@admin_bp.route('/users/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.name = request.form.get('name', user.name).strip()
        user.email = request.form.get('email', user.email).strip()
        user.role = request.form.get('role', user.role)
        user.department = request.form.get('department', user.department or '').strip()
        user.active = bool(request.form.get('active'))
        password = request.form.get('password', '')
        if password:
            user.set_password(password)
        db.session.commit()
        log_action(
            action='admin.user.edit',
            category='utilizador',
            description=f'Utilizador "{user.name}" ({user.email}) editado. Role: "{user.role}", Ativo: {user.active}.',
            target_type='User', target_id=user.id, target_ref=user.email
        )
        flash(f'Utilizador {user.name} atualizado.', 'success')
        return redirect(url_for('admin.users'))
    return render_template('admin/user_form.html', action='edit', user=user)


@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Não pode eliminar o seu próprio utilizador.', 'danger')
        return redirect(url_for('admin.users'))
    uname, uemail = user.name, user.email
    db.session.delete(user)
    db.session.commit()
    log_action(
        action='admin.user.delete',
        category='utilizador',
        description=f'Utilizador "{uname}" ({uemail}) eliminado do sistema.',
        target_type='User', target_ref=uemail
    )
    flash(f'Utilizador {uname} eliminado.', 'success')
    return redirect(url_for('admin.users'))


# ─── Permissions ───────────────────────────────────────────────────────────

@admin_bp.route('/permissions')
@login_required
@admin_required
def permissions():
    all_users = User.query.order_by(User.name).all()
    user_perms = {}
    for u in all_users:
        granted = {p.action for p in u.permissions}
        user_perms[u.id] = granted
    return render_template('admin/permissions.html',
                           users=all_users,
                           user_perms=user_perms,
                           permission_actions=PERMISSION_ACTIONS,
                           role_default_perms=ROLE_DEFAULT_PERMS)


@admin_bp.route('/permissions/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def save_permissions(user_id):
    user = User.query.get_or_404(user_id)
    # Remove all existing permissions for user
    Permission.query.filter_by(user_id=user_id).delete()
    # Re-add checked ones
    granted = []
    for action, label in PERMISSION_ACTIONS:
        if request.form.get(f'perm_{action}'):
            db.session.add(Permission(
                user_id=user_id,
                action=action,
                granted_by_id=current_user.id
            ))
            granted.append(label)
    db.session.commit()
    perms_str = ', '.join(granted) if granted else 'nenhuma'
    log_action(
        action='admin.permissions.save',
        category='permissao',
        description=f'Permissões de "{user.name}" ({user.email}) actualizadas: [{perms_str}].',
        target_type='User', target_id=user.id, target_ref=user.email
    )
    flash(f'Permissões de {user.name} atualizadas.', 'success')
    return redirect(url_for('admin.permissions'))


# ─── Audit Trail ────────────────────────────────────────────────────────────

@admin_bp.route('/audit')
@login_required
@admin_required
def audit_trail():
    from app.models import AuditLog
    category = request.args.get('category', '')
    user_id  = request.args.get('user_id', type=int)
    date_from_str = request.args.get('date_from', '')
    date_to_str   = request.args.get('date_to', '')

    query = AuditLog.query
    if category:
        query = query.filter_by(category=category)
    if user_id:
        query = query.filter_by(user_id=user_id)
    if date_from_str:
        try:
            from datetime import datetime as dt
            query = query.filter(AuditLog.timestamp >= dt.strptime(date_from_str, '%Y-%m-%d'))
        except ValueError:
            pass
    if date_to_str:
        try:
            from datetime import datetime as dt
            # include the whole day
            query = query.filter(AuditLog.timestamp < dt.strptime(date_to_str, '%Y-%m-%d').replace(hour=23, minute=59, second=59))
        except ValueError:
            pass

    logs = query.order_by(AuditLog.timestamp.desc()).limit(500).all()
    all_users = User.query.order_by(User.name).all()
    categories = [
        ('autenticacao', 'Autenticação'),
        ('requisicao',   'Requisições'),
        ('utilizador',   'Utilizadores'),
        ('permissao',    'Permissões'),
        ('admin',        'Administração'),
    ]
    return render_template('admin/audit_trail.html',
                           logs=logs,
                           all_users=all_users,
                           categories=categories,
                           sel_category=category,
                           sel_user_id=user_id,
                           date_from_str=date_from_str,
                           date_to_str=date_to_str)


# ─── Roles ─────────────────────────────────────────────────────────────────

@admin_bp.route('/roles')
@login_required
@admin_required
def roles():
    """List all system roles with their default permissions."""
    # Count users per role
    role_user_counts = {}
    for rc in ROLES_CONFIG:
        role_user_counts[rc['key']] = User.query.filter_by(role=rc['key']).count()
    return render_template('admin/roles.html',
                           roles_config=ROLES_CONFIG,
                           permission_actions=PERMISSION_ACTIONS,
                           role_user_counts=role_user_counts)


@admin_bp.route('/roles/<role_key>')
@login_required
@admin_required
def view_role(role_key):
    """View a single role and the users assigned to it."""
    role_cfg = next((r for r in ROLES_CONFIG if r['key'] == role_key), None)
    if not role_cfg:
        abort(404)
    users_in_role = User.query.filter_by(role=role_key).order_by(User.name).all()
    return render_template('admin/role_detail.html',
                           role=role_cfg,
                           permission_actions=PERMISSION_ACTIONS,
                           users=users_in_role)


# ─── Departments ───────────────────────────────────────────────────────────

@admin_bp.route('/departments')
@login_required
@admin_required
def departments():
    return render_template('admin/departments.html', departments=Department.query.order_by(Department.name).all())


@admin_bp.route('/departments/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_department():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        code = request.form.get('code', '').strip().upper()
        if not name or not code:
            flash('Nome e código são obrigatórios.', 'danger')
            return render_template('admin/department_form.html', action='new', department=None)
        if Department.query.filter_by(code=code).first():
            flash('Código já existe.', 'danger')
            return render_template('admin/department_form.html', action='new', department=None)
        db.session.add(Department(name=name, code=code, active=True))
        db.session.commit()
        flash(f'Departamento {name} criado.', 'success')
        return redirect(url_for('admin.departments'))
    return render_template('admin/department_form.html', action='new', department=None)


@admin_bp.route('/departments/<int:dept_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_department(dept_id):
    dept = Department.query.get_or_404(dept_id)
    if request.method == 'POST':
        dept.name = request.form.get('name', dept.name).strip()
        dept.code = request.form.get('code', dept.code).strip().upper()
        dept.active = bool(request.form.get('active'))
        db.session.commit()
        flash(f'Departamento {dept.name} atualizado.', 'success')
        return redirect(url_for('admin.departments'))
    return render_template('admin/department_form.html', action='edit', department=dept)


@admin_bp.route('/departments/<int:dept_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_department(dept_id):
    dept = Department.query.get_or_404(dept_id)
    db.session.delete(dept)
    db.session.commit()
    flash(f'Departamento {dept.name} eliminado.', 'success')
    return redirect(url_for('admin.departments'))


# ─── Divisions ─────────────────────────────────────────────────────────────

@admin_bp.route('/divisions')
@login_required
@admin_required
def divisions():
    return render_template('admin/divisions.html', divisions=Division.query.order_by(Division.name).all())


@admin_bp.route('/divisions/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_division():
    departments = Department.query.filter_by(active=True).order_by(Department.name).all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        code = request.form.get('code', '').strip().upper()
        description = request.form.get('description', '').strip()
        department_id = request.form.get('department_id') or None
        if not name or not code:
            flash('Nome e código são obrigatórios.', 'danger')
            return render_template('admin/division_form.html', action='new', division=None, departments=departments)
        if Division.query.filter_by(code=code).first():
            flash('Já existe uma divisão com este código.', 'danger')
            return render_template('admin/division_form.html', action='new', division=None, departments=departments)
        db.session.add(Division(name=name, code=code, description=description,
                                department_id=department_id, active=True))
        db.session.commit()
        flash(f'Divisão {name} criada.', 'success')
        return redirect(url_for('admin.divisions'))
    return render_template('admin/division_form.html', action='new', division=None, departments=departments)


@admin_bp.route('/divisions/<int:div_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_division(div_id):
    division = Division.query.get_or_404(div_id)
    departments = Department.query.filter_by(active=True).order_by(Department.name).all()
    if request.method == 'POST':
        division.name = request.form.get('name', division.name).strip()
        division.code = request.form.get('code', division.code).strip().upper()
        division.description = request.form.get('description', division.description or '').strip()
        division.department_id = request.form.get('department_id') or None
        division.active = bool(request.form.get('active'))
        db.session.commit()
        flash(f'Divisão {division.name} atualizada.', 'success')
        return redirect(url_for('admin.divisions'))
    return render_template('admin/division_form.html', action='edit', division=division, departments=departments)


@admin_bp.route('/divisions/<int:div_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_division(div_id):
    division = Division.query.get_or_404(div_id)
    db.session.delete(division)
    db.session.commit()
    flash(f'Divisão {division.name} eliminada.', 'success')
    return redirect(url_for('admin.divisions'))


# ─── Operator Types ─────────────────────────────────────────────────────────

@admin_bp.route('/operator-types')
@login_required
@admin_required
def operator_types():
    types = OperatorType.query.order_by(OperatorType.sort_order, OperatorType.name).all()
    return render_template('admin/operator_types.html', operator_types=types)


@admin_bp.route('/operator-types/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_operator_type():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category = request.form.get('category', 'geral')
        sort_order = int(request.form.get('sort_order', 0) or 0)
        if not name:
            flash('Nome é obrigatório.', 'danger')
            return render_template('admin/operator_type_form.html', action='new', ot=None)
        db.session.add(OperatorType(name=name, category=category, sort_order=sort_order, active=True))
        db.session.commit()
        flash(f'Tipo de operador "{name}" criado.', 'success')
        return redirect(url_for('admin.operator_types'))
    return render_template('admin/operator_type_form.html', action='new', ot=None)


@admin_bp.route('/operator-types/<int:ot_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_operator_type(ot_id):
    ot = OperatorType.query.get_or_404(ot_id)
    if request.method == 'POST':
        ot.name = request.form.get('name', ot.name).strip()
        ot.category = request.form.get('category', ot.category)
        ot.sort_order = int(request.form.get('sort_order', ot.sort_order) or 0)
        ot.active = bool(request.form.get('active'))
        db.session.commit()
        flash(f'Tipo de operador "{ot.name}" atualizado.', 'success')
        return redirect(url_for('admin.operator_types'))
    return render_template('admin/operator_type_form.html', action='edit', ot=ot)


@admin_bp.route('/operator-types/<int:ot_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_operator_type(ot_id):
    ot = OperatorType.query.get_or_404(ot_id)
    db.session.delete(ot)
    db.session.commit()
    flash(f'Tipo de operador "{ot.name}" eliminado.', 'success')
    return redirect(url_for('admin.operator_types'))


# ─── Esteva Companies ───────────────────────────────────────────────────────

@admin_bp.route('/esteva-companies')
@login_required
@admin_required
def esteva_companies():
    companies = EstevaCompany.query.order_by(EstevaCompany.name).all()
    return render_template('admin/esteva_companies.html', companies=companies)


@admin_bp.route('/esteva-companies/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_esteva_company():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        code = request.form.get('code', '').strip().upper()
        contact_info = request.form.get('contact_info', '').strip()
        if not name or not code:
            flash('Nome e código são obrigatórios.', 'danger')
            return render_template('admin/esteva_company_form.html', action='new', company=None)
        if EstevaCompany.query.filter_by(code=code).first():
            flash('Código já existe.', 'danger')
            return render_template('admin/esteva_company_form.html', action='new', company=None)
        db.session.add(EstevaCompany(name=name, code=code, contact_info=contact_info, active=True))
        db.session.commit()
        flash(f'Empresa "{name}" criada.', 'success')
        return redirect(url_for('admin.esteva_companies'))
    return render_template('admin/esteva_company_form.html', action='new', company=None)


@admin_bp.route('/esteva-companies/<int:co_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_esteva_company(co_id):
    company = EstevaCompany.query.get_or_404(co_id)
    if request.method == 'POST':
        company.name = request.form.get('name', company.name).strip()
        company.code = request.form.get('code', company.code).strip().upper()
        company.contact_info = request.form.get('contact_info', company.contact_info or '').strip()
        company.active = bool(request.form.get('active'))
        db.session.commit()
        flash(f'Empresa "{company.name}" atualizada.', 'success')
        return redirect(url_for('admin.esteva_companies'))
    return render_template('admin/esteva_company_form.html', action='edit', company=company)


@admin_bp.route('/esteva-companies/<int:co_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_esteva_company(co_id):
    company = EstevaCompany.query.get_or_404(co_id)
    db.session.delete(company)
    db.session.commit()
    flash(f'Empresa "{company.name}" eliminada.', 'success')
    return redirect(url_for('admin.esteva_companies'))


# ─── Shifts ────────────────────────────────────────────────────────────────

@admin_bp.route('/shifts')
@login_required
@admin_required
def shifts():
    return render_template('admin/shifts.html', shifts=Shift.query.order_by(Shift.name).all())


@admin_bp.route('/shifts/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_shift():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        start_time = request.form.get('start_time', '').strip()
        end_time = request.form.get('end_time', '').strip()
        if not name or not start_time or not end_time:
            flash('Nome, hora de início e hora de fim são obrigatórios.', 'danger')
            return render_template('admin/shift_form.html', action='new', shift=None)
        db.session.add(Shift(name=name, start_time=start_time, end_time=end_time, active=True))
        db.session.commit()
        flash(f'Shift "{name}" criado.', 'success')
        return redirect(url_for('admin.shifts'))
    return render_template('admin/shift_form.html', action='new', shift=None)


@admin_bp.route('/shifts/<int:shift_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_shift(shift_id):
    shift = Shift.query.get_or_404(shift_id)
    if request.method == 'POST':
        shift.name = request.form.get('name', shift.name).strip()
        shift.start_time = request.form.get('start_time', shift.start_time).strip()
        shift.end_time = request.form.get('end_time', shift.end_time).strip()
        shift.active = bool(request.form.get('active'))
        db.session.commit()
        flash(f'Shift "{shift.name}" atualizado.', 'success')
        return redirect(url_for('admin.shifts'))
    return render_template('admin/shift_form.html', action='edit', shift=shift)


@admin_bp.route('/shifts/<int:shift_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_shift(shift_id):
    shift = Shift.query.get_or_404(shift_id)
    db.session.delete(shift)
    db.session.commit()
    flash(f'Shift "{shift.name}" eliminado.', 'success')
    return redirect(url_for('admin.shifts'))


# ─── Staff ─────────────────────────────────────────────────────────────────

@admin_bp.route('/staff')
@login_required
@admin_required
def staff():
    all_staff = StaffMember.query.order_by(StaffMember.name).all()
    return render_template('admin/staff.html', staff=all_staff)


@admin_bp.route('/staff/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_staff():
    operator_types = OperatorType.query.filter_by(active=True).order_by(OperatorType.sort_order).all()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        employee_id = request.form.get('employee_id', '').strip()
        category = request.form.get('category', '').strip()
        if not name or not employee_id or not category:
            flash('Todos os campos são obrigatórios.', 'danger')
            return render_template('admin/staff_form.html', action='new', staff=None, operator_types=operator_types)
        if StaffMember.query.filter_by(employee_id=employee_id).first():
            flash('Já existe um trabalhador com este número de funcionário.', 'danger')
            return render_template('admin/staff_form.html', action='new', staff=None, operator_types=operator_types)
        db.session.add(StaffMember(name=name, employee_id=employee_id, category=category, active=True))
        db.session.commit()
        flash(f'Trabalhador {name} criado.', 'success')
        return redirect(url_for('admin.staff'))
    return render_template('admin/staff_form.html', action='new', staff=None, operator_types=operator_types)


@admin_bp.route('/staff/<int:staff_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_staff(staff_id):
    operator_types = OperatorType.query.filter_by(active=True).order_by(OperatorType.sort_order).all()
    member = StaffMember.query.get_or_404(staff_id)
    if request.method == 'POST':
        member.name = request.form.get('name', member.name).strip()
        member.employee_id = request.form.get('employee_id', member.employee_id).strip()
        member.category = request.form.get('category', member.category)
        member.active = bool(request.form.get('active'))
        db.session.commit()
        flash(f'Trabalhador {member.name} atualizado.', 'success')
        return redirect(url_for('admin.staff'))
    return render_template('admin/staff_form.html', action='edit', staff=member, operator_types=operator_types)


@admin_bp.route('/staff/<int:staff_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_staff(staff_id):
    member = StaffMember.query.get_or_404(staff_id)
    db.session.delete(member)
    db.session.commit()
    flash(f'Trabalhador {member.name} eliminado.', 'success')
    return redirect(url_for('admin.staff'))
