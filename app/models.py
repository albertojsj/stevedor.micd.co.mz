import json
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


# ---------------------------------------------------------------------------
# Department
# ---------------------------------------------------------------------------
class Department(db.Model):
    __tablename__ = 'departments'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), nullable=False, unique=True)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    divisions = db.relationship('Division', backref='department', lazy=True)

    def __repr__(self):
        return f'<Department {self.code}>'


# ---------------------------------------------------------------------------
# Division
# ---------------------------------------------------------------------------
class Division(db.Model):
    __tablename__ = 'divisions'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), nullable=False, unique=True)
    description = db.Column(db.String(255))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('RequisitionItem', backref='division', lazy=True)

    def __repr__(self):
        return f'<Division {self.code}>'


# ---------------------------------------------------------------------------
# OperatorType  (configurable staff / equipment types)
# ---------------------------------------------------------------------------
class OperatorType(db.Model):
    __tablename__ = 'operator_types'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), default='geral')
    # category: estivadores | operadores | equipamento | geral
    active = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    staff_lines = db.relationship('RequisitionItemStaff', backref='operator_type', lazy=True)

    def __repr__(self):
        return f'<OperatorType {self.name}>'


# ---------------------------------------------------------------------------
# EstevaCompany  (stevedoring companies)
# ---------------------------------------------------------------------------
class EstevaCompany(db.Model):
    __tablename__ = 'esteva_companies'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    code = db.Column(db.String(20), nullable=False, unique=True)
    contact_info = db.Column(db.String(255))
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    allocations = db.relationship('RequisitionAllocation', backref='company', lazy=True)

    def __repr__(self):
        return f'<EstevaCompany {self.code}>'


# ---------------------------------------------------------------------------
# Shift
# ---------------------------------------------------------------------------
class Shift(db.Model):
    __tablename__ = 'shifts'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)   # "07:00"
    end_time = db.Column(db.String(10), nullable=False)     # "19:00"
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    requisitions = db.relationship('Requisition', backref='shift', lazy=True)

    @property
    def label(self):
        return f'{self.name} ({self.start_time}\u2013{self.end_time})'

    def __repr__(self):
        return f'<Shift {self.name}>'


# ---------------------------------------------------------------------------
# Permission
# ---------------------------------------------------------------------------
PERMISSION_ACTIONS = [
    ('can_requisitar',   'Criar Requisições'),
    ('can_aprovar',      'Aprovar Requisições'),
    ('can_alocar',       'Alocar Pessoal (distribuição por empresas)'),
    ('can_validar',      'Validar Requisições (confirmação de recepção)'),
    ('can_hse',          'Upload Lista de Entrada MICD (HSE)'),
    ('can_reconciliar',  'Reconciliar Requisições'),
    ('can_visualizar',   'Apenas Visualizar (relatórios e exportação de documentos)'),
    ('can_admin',        'Acesso ao Painel de Administração'),
]

# Defaults por role (espelha _has_perm fallback) — exposto para o painel de permissões
ROLE_DEFAULT_PERMS = {
    'admin':              {'can_requisitar', 'can_aprovar', 'can_alocar', 'can_validar', 'can_hse', 'can_reconciliar', 'can_admin'},
    'requisitor':         {'can_requisitar', 'can_validar'},
    'supervisor_interno': {'can_aprovar', 'can_alocar', 'can_admin'},
    'supervisor_estiva':  {'can_alocar', 'can_admin'},
    'validador':          {'can_validar'},
    'hse':                {'can_hse'},
    'reconciliador':      {'can_reconciliar'},
    'visualizador':       {'can_visualizar'},
}

# Descrição e permissões de cada role — usado no painel de gestão de roles
ROLES_CONFIG = [
    {
        'key':   'admin',
        'label': 'Administrador',
        'desc':  'Acesso total ao sistema.',
        'perms': {'can_requisitar', 'can_aprovar', 'can_alocar', 'can_validar', 'can_hse', 'can_reconciliar', 'can_admin'},
    },
    {
        'key':   'requisitor',
        'label': 'Requisitor',
        'desc':  'Cria requisições e valida a recepção.',
        'perms': {'can_requisitar', 'can_validar'},
    },
    {
        'key':   'supervisor_interno',
        'label': 'Supervisor Interno',
        'desc':  'Aprova requisições e aloca pessoal por empresa.',
        'perms': {'can_aprovar', 'can_alocar', 'can_admin'},
    },
    {
        'key':   'supervisor_estiva',
        'label': 'Supervisor de Estiva',
        'desc':  'Aloca pessoal por empresa de estiva.',
        'perms': {'can_alocar', 'can_admin'},
    },
    {
        'key':   'validador',
        'label': 'Validador',
        'desc':  'Confirma a recepção de pessoal.',
        'perms': {'can_validar'},
    },
    {
        'key':   'hse',
        'label': 'HSE',
        'desc':  'Representante do departamento HSE — faz upload da lista de registo de entrada na MICD.',
        'perms': {'can_hse'},
    },
    {
        'key':   'reconciliador',
        'label': 'Reconciliador',
        'desc':  'Reconcilia requisições após validação e upload HSE.',
        'perms': {'can_reconciliar'},
    },
    {
        'key':   'visualizador',
        'label': 'Visualizador',
        'desc':  'Apenas visualiza requisições, relatórios e exporta documentos. Não pode criar nem alterar dados.',
        'perms': {'can_visualizar'},
    },
]


class Permission(db.Model):
    __tablename__ = 'permissions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(50), nullable=False)
    granted_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    granted_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'action', name='uq_user_action'),
    )

    user = db.relationship('User', foreign_keys=[user_id], backref='permissions')
    granted_by = db.relationship('User', foreign_keys=[granted_by_id])

    def __repr__(self):
        return f'<Permission {self.action} -> user {self.user_id}>'


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(100))
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    requisitions_created = db.relationship(
        'Requisition', foreign_keys='Requisition.created_by_id', backref='creator', lazy=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def _has_perm(self, action):
        """Check permission table first, then fall back to role defaults."""
        perm = Permission.query.filter_by(user_id=self.id, action=action).first()
        if perm is not None:
            return True
        # Role-based fallback
        role_defaults = {
            'admin': ['can_requisitar', 'can_aprovar', 'can_alocar', 'can_validar', 'can_hse', 'can_reconciliar', 'can_admin'],
            'requisitor': ['can_requisitar', 'can_validar'],
            'supervisor_interno': ['can_aprovar', 'can_alocar', 'can_admin'],
            'supervisor_estiva': ['can_alocar', 'can_admin'],
            'validador': ['can_validar'],
            'hse': ['can_hse'],
            'reconciliador': ['can_reconciliar'],
            'visualizador': ['can_visualizar'],
        }
        return action in role_defaults.get(self.role, [])

    def can_create_requisition(self):
        return self._has_perm('can_requisitar')

    def can_approve_internal(self):
        return self._has_perm('can_aprovar')

    def can_allocate(self):
        return self._has_perm('can_alocar')

    def can_validate(self):
        return self._has_perm('can_validar')

    def can_hse_upload(self):
        return self._has_perm('can_hse')

    def can_reconcile(self):
        return self._has_perm('can_reconciliar')

    def can_view_only(self):
        """True when the user has the visualizador role/permission and no action permissions."""
        return self._has_perm('can_visualizar')

    def is_admin(self):
        return self.role == 'admin' or self._has_perm('can_admin')

    @property
    def role_label(self):
        labels = {
            'requisitor': 'Requisitor',
            'supervisor_interno': 'Supervisor Interno',
            'supervisor_estiva': 'Supervisor de Estiva',
            'validador': 'Validador',
            'hse': 'HSE',
            'reconciliador': 'Reconciliador',
            'visualizador': 'Visualizador',
            'admin': 'Administrador'
        }
        return labels.get(self.role, self.role)

    def __repr__(self):
        return f'<User {self.email}>'


# ---------------------------------------------------------------------------
# Requisition
# ---------------------------------------------------------------------------
class Requisition(db.Model):
    __tablename__ = 'requisitions'

    id = db.Column(db.Integer, primary_key=True)
    ref_number = db.Column(db.String(50), unique=True, nullable=False)
    created_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    requisition_date = db.Column(db.Date, nullable=False)
    shift_id = db.Column(db.Integer, db.ForeignKey('shifts.id'), nullable=True)

    # Status: submitted → approved_internal → hse_pending → reconciliation_pending → reconciled | rejected | changes_requested
    status = db.Column(db.String(50), default='submitted')

    # Approval + allocation (done together by approver)
    approved_by_internal_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    approved_internal_at = db.Column(db.DateTime, nullable=True)
    internal_notes = db.Column(db.Text, nullable=True)

    # Changes requested
    changes_notes = db.Column(db.Text, nullable=True)

    # Validation (by requester — confirms reception, uploads document)
    validated_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    validated_at = db.Column(db.DateTime, nullable=True)
    validation_notes = db.Column(db.Text, nullable=True)
    validation_document_path = db.Column(db.String(255), nullable=True)

    # HSE upload (after validation — lista de registo de entrada na MICD)
    hse_uploaded_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    hse_uploaded_at = db.Column(db.DateTime, nullable=True)
    hse_notes = db.Column(db.Text, nullable=True)
    hse_document_path = db.Column(db.String(255), nullable=True)

    # Reconciliation
    reconciled_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    reconciled_at = db.Column(db.DateTime, nullable=True)
    reconciliation_notes = db.Column(db.Text, nullable=True)

    approver_internal = db.relationship('User', foreign_keys=[approved_by_internal_id])
    validator = db.relationship('User', foreign_keys=[validated_by_id])
    hse_uploader = db.relationship('User', foreign_keys=[hse_uploaded_by_id])
    reconciled_by = db.relationship('User', foreign_keys=[reconciled_by_id])
    items = db.relationship('RequisitionItem', backref='requisition', lazy=True, cascade='all, delete-orphan')

    @property
    def status_label(self):
        labels = {
            'submitted': 'Submetido',
            'approved_internal': 'Aprovado / Alocado',
            'changes_requested': 'Alterações Solicitadas',
            'validated': 'Validado',
            'hse_pending': 'Aguarda HSE',
            'reconciliation_pending': 'Aguarda Reconciliação',
            'reconciled': 'Reconciliado',
            'rejected': 'Rejeitado'
        }
        return labels.get(self.status, self.status)

    @property
    def status_color(self):
        colors = {
            'submitted': 'warning',
            'approved_internal': 'info',
            'changes_requested': 'danger',
            'validated': 'success',
            'hse_pending': 'teal',
            'reconciliation_pending': 'purple',
            'reconciled': 'dark',
            'rejected': 'secondary'
        }
        return colors.get(self.status, 'secondary')

    @property
    def total_workers(self):
        return sum(item.total_requested for item in self.items)

    def __repr__(self):
        return f'<Requisition {self.ref_number}>'


# ---------------------------------------------------------------------------
# RequisitionItem
# ---------------------------------------------------------------------------
class RequisitionItem(db.Model):
    __tablename__ = 'requisition_items'

    id = db.Column(db.Integer, primary_key=True)
    requisition_id = db.Column(db.Integer, db.ForeignKey('requisitions.id'), nullable=False)
    division_id = db.Column(db.Integer, db.ForeignKey('divisions.id'), nullable=False)
    bookings_json = db.Column(db.Text, default='[]')
    notes = db.Column(db.Text)

    staff_lines = db.relationship(
        'RequisitionItemStaff', backref='item', lazy=True, cascade='all, delete-orphan'
    )

    def get_bookings(self):
        try:
            return json.loads(self.bookings_json or '[]')
        except Exception:
            return []

    def set_bookings(self, bookings_list):
        self.bookings_json = json.dumps(bookings_list)

    @property
    def total_requested(self):
        return sum(s.requested_qty for s in self.staff_lines)

    def __repr__(self):
        return f'<RequisitionItem {self.id}>'


# ---------------------------------------------------------------------------
# RequisitionItemStaff  (one row per operator type per item)
# ---------------------------------------------------------------------------
class RequisitionItemStaff(db.Model):
    __tablename__ = 'requisition_item_staff'

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('requisition_items.id'), nullable=False)
    operator_type_id = db.Column(db.Integer, db.ForeignKey('operator_types.id'), nullable=False)
    requested_qty = db.Column(db.Integer, default=0)

    allocations = db.relationship(
        'RequisitionAllocation', backref='staff_line', lazy=True, cascade='all, delete-orphan'
    )

    @property
    def total_allocated(self):
        return sum(a.quantity for a in self.allocations)

    def __repr__(self):
        return f'<RequisitionItemStaff item={self.item_id} type={self.operator_type_id} qty={self.requested_qty}>'


# ---------------------------------------------------------------------------
# RequisitionAllocation  (per esteva company per staff line)
# ---------------------------------------------------------------------------
class RequisitionAllocation(db.Model):
    __tablename__ = 'requisition_allocations'

    id = db.Column(db.Integer, primary_key=True)
    staff_line_id = db.Column(db.Integer, db.ForeignKey('requisition_item_staff.id'), nullable=False)
    esteva_company_id = db.Column(db.Integer, db.ForeignKey('esteva_companies.id'), nullable=False)
    quantity = db.Column(db.Integer, default=0)

    def __repr__(self):
        return f'<RequisitionAllocation line={self.staff_line_id} company={self.esteva_company_id} qty={self.quantity}>'


# ---------------------------------------------------------------------------
# StaffMember  (physical workers register — for reference)
# ---------------------------------------------------------------------------
class StaffMember(db.Model):
    __tablename__ = 'staff_members'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<StaffMember {self.employee_id}>'


# ---------------------------------------------------------------------------
# AuditLog  (immutable record of every action performed in the system)
# ---------------------------------------------------------------------------
class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Who
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    user_name = db.Column(db.String(150), nullable=False)  # snapshot — preserved even if user deleted
    user_email = db.Column(db.String(150), nullable=False)
    user_role = db.Column(db.String(50), nullable=True)

    # What
    action = db.Column(db.String(100), nullable=False)   # e.g. 'req.submit', 'req.approve', 'admin.user.create'
    category = db.Column(db.String(50), nullable=False)  # 'requisicao' | 'utilizador' | 'admin' | 'autenticacao' | 'permissao'
    description = db.Column(db.Text, nullable=False)     # human-readable sentence

    # Context
    target_type = db.Column(db.String(50), nullable=True)   # 'Requisition', 'User', …
    target_id = db.Column(db.Integer, nullable=True)
    target_ref = db.Column(db.String(100), nullable=True)   # e.g. requisition ref_number

    # Request info
    ip_address = db.Column(db.String(50), nullable=True)

    user = db.relationship('User', foreign_keys=[user_id])

    def __repr__(self):
        return f'<AuditLog {self.action} by {self.user_email} at {self.timestamp}>'
