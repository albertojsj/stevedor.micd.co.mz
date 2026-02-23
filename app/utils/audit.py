"""
Audit Trail utility.

Call log_action() anywhere in routes to record an immutable audit entry.
The write is fire-and-forget: if it fails (e.g. during a DB transaction
rollback), the error is swallowed so it never breaks the actual operation.
"""
from datetime import datetime
from flask import request as flask_request
from flask_login import current_user
from app import db
from app.models import AuditLog


def log_action(action, category, description,
               target_type=None, target_id=None, target_ref=None):
    """Insert one AuditLog row.

    Args:
        action      (str): Short machine code, e.g. 'req.submit'
        category    (str): 'requisicao' | 'utilizador' | 'permissao' | 'admin' | 'autenticacao'
        description (str): Human-readable sentence in Portuguese.
        target_type (str): Model name, e.g. 'Requisition'
        target_id   (int): PK of the target record.
        target_ref  (str): Human-friendly identifier, e.g. 'REQ20250221001'
    """
    try:
        # Identify the actor — may be anonymous (login page)
        if current_user and current_user.is_authenticated:
            uid = current_user.id
            uname = current_user.name
            uemail = current_user.email
            urole = current_user.role
        else:
            uid = None
            uname = 'Sistema'
            uemail = '-'
            urole = None

        ip = None
        try:
            ip = flask_request.remote_addr
        except Exception:
            pass

        entry = AuditLog(
            timestamp=datetime.utcnow(),
            user_id=uid,
            user_name=uname,
            user_email=uemail,
            user_role=urole,
            action=action,
            category=category,
            description=description,
            target_type=target_type,
            target_id=target_id,
            target_ref=target_ref,
            ip_address=ip,
        )
        db.session.add(entry)
        db.session.commit()
    except Exception:
        # Never let audit failure break the main operation
        try:
            db.session.rollback()
        except Exception:
            pass
