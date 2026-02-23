from app import db
from app.models import (
    User, Division, Department, StaffMember,
    OperatorType, EstevaCompany, Shift
)


def seed_initial_data():
    _seed_departments()
    _seed_divisions()
    _seed_operator_types()
    _seed_shifts()
    _seed_esteva_companies()
    _seed_users()
    _seed_staff()


def _seed_departments():
    defaults = [
        {'name': 'Operações', 'code': 'OPS'},
        {'name': 'Depot', 'code': 'DEP'},
        {'name': 'HSE', 'code': 'HSE'},
    ]
    for d in defaults:
        if not Department.query.filter_by(code=d['code']).first():
            db.session.add(Department(**d, active=True))
    db.session.commit()


def _seed_divisions():
    ops = Department.query.filter_by(code='OPS').first()
    dep = Department.query.filter_by(code='DEP').first()
    hse = Department.query.filter_by(code='HSE').first()

    defaults = [
        {'name': 'Armazém',          'code': 'ARM',  'description': 'Operações de armazém',      'dept': ops},
        {'name': 'Slab',             'code': 'SLAB', 'description': 'Operações de Slab',          'dept': ops},
        {'name': 'Container Repair', 'code': 'CTR',  'description': 'Reparação de contentores',  'dept': dep},
        {'name': 'Gate',             'code': 'GATE', 'description': 'Operações de Gate',          'dept': dep},
        {'name': 'Weighbridge',      'code': 'WBR',  'description': 'Operações de Weighbridge',  'dept': dep},
        {'name': 'HSE',              'code': 'HSE',  'description': 'Health, Safety & Environment', 'dept': hse},
    ]
    for d in defaults:
        if not Division.query.filter_by(code=d['code']).first():
            db.session.add(Division(
                name=d['name'], code=d['code'], description=d['description'],
                department_id=d['dept'].id if d['dept'] else None,
                active=True
            ))
    db.session.commit()


def _seed_operator_types():
    defaults = [
        {'name': 'Serviços Gerais',       'category': 'geral',        'sort_order': 1},
        {'name': 'Estivadores Grupo 6',   'category': 'estivadores',  'sort_order': 2},
        {'name': 'Estivadores Grupo 8',   'category': 'estivadores',  'sort_order': 3},
        {'name': 'Estivadores Grupo 10',  'category': 'estivadores',  'sort_order': 4},
        {'name': 'Operadores',            'category': 'operadores',   'sort_order': 5},
        {'name': 'ITV',                   'category': 'operadores',   'sort_order': 6},
        {'name': 'Forklift',              'category': 'equipamento',  'sort_order': 7},
        {'name': 'Reachstacker',          'category': 'equipamento',  'sort_order': 8},
        {'name': 'Payloader',             'category': 'equipamento',  'sort_order': 9},
    ]
    for ot in defaults:
        if not OperatorType.query.filter_by(name=ot['name']).first():
            db.session.add(OperatorType(**ot, active=True))
    db.session.commit()


def _seed_shifts():
    defaults = [
        {'name': 'Diurno',   'start_time': '07:00', 'end_time': '19:00'},
        {'name': 'Noturno',  'start_time': '19:00', 'end_time': '07:00'},
    ]
    for s in defaults:
        if not Shift.query.filter_by(name=s['name']).first():
            db.session.add(Shift(**s, active=True))
    db.session.commit()


def _seed_esteva_companies():
    defaults = [
        {'name': 'Empresa de Estiva 1', 'code': 'EST1', 'contact_info': ''},
        {'name': 'Empresa de Estiva 2', 'code': 'EST2', 'contact_info': ''},
        {'name': 'Empresa de Estiva 3', 'code': 'EST3', 'contact_info': ''},
    ]
    for ec in defaults:
        if not EstevaCompany.query.filter_by(code=ec['code']).first():
            db.session.add(EstevaCompany(**ec, active=True))
    db.session.commit()


def _seed_users():
    # Only the admin account is created automatically.
    # All other users must be created by the admin via the admin panel.
    if not User.query.filter_by(email='admin@micd.co.mz').first():
        admin = User(name='Administrador MICD', email='admin@micd.co.mz',
                     role='admin', department='TI', active=True)
        admin.set_password('Admin@MICD2025!')
        db.session.add(admin)
    db.session.commit()


def _seed_staff():
    pass  # Staff members are added via the admin panel, not seeded automatically.
