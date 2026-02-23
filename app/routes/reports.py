from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request, send_file
from flask_login import login_required
from app.models import Requisition, Division, EstevaCompany
from app.utils.pdf_generator import generate_report_pdf

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


def _resolve_dates(period, date_from_str, date_to_str):
    today = date.today()
    if period == 'daily':
        return today, today
    elif period == 'monthly':
        return today.replace(day=1), today
    elif period == 'annual':
        return today.replace(month=1, day=1), today
    elif period == 'custom':
        try:
            df = datetime.strptime(date_from_str, '%Y-%m-%d').date() if date_from_str else today.replace(day=1)
            dt = datetime.strptime(date_to_str, '%Y-%m-%d').date() if date_to_str else today
            return df, dt
        except ValueError:
            return today.replace(day=1), today
    return today.replace(day=1), today


@reports_bp.route('/')
@login_required
def index():
    period        = request.args.get('period', 'monthly')
    date_from_str = request.args.get('date_from', '')
    date_to_str   = request.args.get('date_to', '')
    status_filter  = request.args.get('status', '')
    company_filter = request.args.get('company', '')

    date_from, date_to = _resolve_dates(period, date_from_str, date_to_str)

    query = Requisition.query.filter(
        Requisition.requisition_date >= date_from,
        Requisition.requisition_date <= date_to
    )
    if status_filter:
        query = query.filter_by(status=status_filter)

    requisitions = query.order_by(Requisition.requisition_date.desc()).all()

    # Company filter: keep only reqs that have allocations to the selected company
    company_obj = None
    if company_filter:
        try:
            company_obj = EstevaCompany.query.get(int(company_filter))
        except (ValueError, TypeError):
            company_obj = None
        if company_obj:
            requisitions = [
                r for r in requisitions
                if any(
                    a.esteva_company_id == company_obj.id
                    for item in r.items
                    for sl in item.staff_lines
                    for a in sl.allocations
                )
            ]

    # Stats
    total = len(requisitions)
    total_workers = sum(r.total_workers for r in requisitions)
    by_status = {}
    for r in requisitions:
        by_status[r.status] = by_status.get(r.status, 0) + 1

    # By division
    divisions = Division.query.filter_by(active=True).all()
    div_stats = []
    for div in divisions:
        div_reqs = [r for r in requisitions if any(item.division_id == div.id for item in r.items)]
        div_workers = sum(
            sum(item.total_requested for item in r.items if item.division_id == div.id)
            for r in div_reqs
        )
        div_stats.append({'division': div, 'count': len(div_reqs), 'workers': div_workers})

    # By esteva company
    companies = EstevaCompany.query.filter_by(active=True).order_by(EstevaCompany.name).all()
    company_stats = []
    for co in companies:
        co_reqs = [
            r for r in requisitions
            if any(
                a.esteva_company_id == co.id
                for item in r.items
                for sl in item.staff_lines
                for a in sl.allocations
            )
        ]
        co_workers = sum(
            a.quantity
            for r in co_reqs
            for item in r.items
            for sl in item.staff_lines
            for a in sl.allocations
            if a.esteva_company_id == co.id
        )
        company_stats.append({'company': co, 'count': len(co_reqs), 'workers': co_workers})

    return render_template(
        'reports/index.html',
        requisitions=requisitions,
        period=period,
        date_from=date_from,
        date_to=date_to,
        date_from_str=date_from.isoformat(),
        date_to_str=date_to.isoformat(),
        status_filter=status_filter,
        company_filter=company_filter,
        total=total,
        total_workers=total_workers,
        by_status=by_status,
        div_stats=div_stats,
        companies=companies,
        company_stats=company_stats,
    )


@reports_bp.route('/export-pdf')
@login_required
def export_pdf():
    period        = request.args.get('period', 'monthly')
    date_from_str = request.args.get('date_from', '')
    date_to_str   = request.args.get('date_to', '')
    status_filter  = request.args.get('status', '')
    company_filter = request.args.get('company', '')

    date_from, date_to = _resolve_dates(period, date_from_str, date_to_str)

    query = Requisition.query.filter(
        Requisition.requisition_date >= date_from,
        Requisition.requisition_date <= date_to
    )
    if status_filter:
        query = query.filter_by(status=status_filter)

    requisitions = query.order_by(Requisition.requisition_date.desc()).all()

    company_obj = None
    if company_filter:
        try:
            company_obj = EstevaCompany.query.get(int(company_filter))
        except (ValueError, TypeError):
            company_obj = None
        if company_obj:
            requisitions = [
                r for r in requisitions
                if any(
                    a.esteva_company_id == company_obj.id
                    for item in r.items
                    for sl in item.staff_lines
                    for a in sl.allocations
                )
            ]

    pdf_buffer = generate_report_pdf(requisitions, filters={
        'period': period, 'date_from': date_from, 'date_to': date_to,
        'status': status_filter, 'company': company_obj.name if company_obj else ''
    })

    filename = f'relatorio-{date_from.isoformat()}-{date_to.isoformat()}.pdf'
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )
