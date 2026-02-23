from flask import current_app, url_for
from flask_mail import Message
from app import mail
from app.models import User


def send_password_reset_email(user, token):
    """Send password reset link to the user."""
    reset_url = url_for('auth.reset_password', token=token, _external=True)
    msg = Message(
        subject='[MICD] Recuperação de Password',
        recipients=[user.email]
    )
    msg.html = f"""
    <h2>Recuperação de Password — MICD</h2>
    <p>Olá <strong>{user.name}</strong>,</p>
    <p>Recebemos um pedido de recuperação de password para a sua conta.</p>
    <p>Clique no botão abaixo para definir uma nova password:<br>
       (o link é válido durante <strong>1 hora</strong>)</p>
    <p style="text-align:center; margin: 1.5rem 0;">
        <a href="{reset_url}"
           style="background:#1a365d; color:#fff; padding:0.75rem 2rem;
                  border-radius:6px; text-decoration:none; font-weight:600;">
            Redefinir Password
        </a>
    </p>
    <p>Se não solicitou esta recuperação, ignore este email — a sua password não será alterada.</p>
    <hr>
    <p><em>MICD - Maputo Intermodal Container Depot, SA</em></p>
    """
    mail.send(msg)


def notify_reconciler(req):
    """Notify all reconciliadores when a requisition is validated."""
    try:
        reconcilers = User.query.filter_by(role='reconciliador', active=True).all()
        if not reconcilers:
            # Also check admins as fallback
            reconcilers = User.query.filter_by(role='admin', active=True).all()
        if not reconcilers:
            return
        recipients = [r.email for r in reconcilers]
        msg = Message(
            subject=f'[MICD] Requisição Validada - Aguarda Reconciliação - {req.ref_number}',
            recipients=recipients
        )
        msg.html = f"""
        <h2>Requisição Validada - Aguarda Reconciliação</h2>
        <p>A seguinte requisição foi validada pelo requisitor e aguarda reconciliação.</p>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr><td><strong>Referência</strong></td><td>{req.ref_number}</td></tr>
            <tr><td><strong>Criado por</strong></td><td>{req.creator.name}</td></tr>
            <tr><td><strong>Data da Requisição</strong></td><td>{req.requisition_date.strftime('%d/%m/%Y')}</td></tr>
            <tr><td><strong>Validado por</strong></td><td>{req.validator.name if req.validator else 'N/A'}</td></tr>
        </table>
        <p>Por favor aceda ao sistema para confirmar a reconciliação.</p>
        <p><em>MICD - Maputo Intermodal Container Depot, SA</em></p>
        """
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f'Error sending email to reconciler: {e}')


def notify_internal_supervisor(req):
    """Notify all internal supervisors when a requisition is submitted."""
    try:
        supervisors = User.query.filter_by(role='supervisor_interno', active=True).all()
        if not supervisors:
            return
        recipients = [s.email for s in supervisors]
        msg = Message(
            subject=f'[MICD] Nova Requisição Submetida - {req.ref_number}',
            recipients=recipients
        )
        msg.html = f"""
        <h2>Nova Requisição de Estivadores</h2>
        <p>Uma nova requisição foi submetida e aguarda a sua aprovação interna.</p>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr><td><strong>Referência</strong></td><td>{req.ref_number}</td></tr>
            <tr><td><strong>Criado por</strong></td><td>{req.creator.name}</td></tr>
            <tr><td><strong>Data da Requisição</strong></td><td>{req.requisition_date.strftime('%d/%m/%Y')}</td></tr>
            <tr><td><strong>Total de Trabalhadores</strong></td><td>{req.total_workers}</td></tr>
        </table>
        <p>Por favor aceda ao sistema para rever e aprovar a requisição.</p>
        <p><em>MICD - Maputo Intermodal Container Depot, SA</em></p>
        """
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f'Error sending email to internal supervisor: {e}')


def notify_estiva_supervisor(req):
    """Notify all estiva supervisors when a requisition is approved internally."""
    try:
        supervisors = User.query.filter_by(role='supervisor_estiva', active=True).all()
        if not supervisors:
            return
        recipients = [s.email for s in supervisors]
        msg = Message(
            subject=f'[MICD] Requisição Aprovada - Aguarda Alocação - {req.ref_number}',
            recipients=recipients
        )
        msg.html = f"""
        <h2>Requisição Aprovada Internamente</h2>
        <p>A seguinte requisição foi aprovada internamente e aguarda alocação de pessoal.</p>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr><td><strong>Referência</strong></td><td>{req.ref_number}</td></tr>
            <tr><td><strong>Criado por</strong></td><td>{req.creator.name}</td></tr>
            <tr><td><strong>Data da Requisição</strong></td><td>{req.requisition_date.strftime('%d/%m/%Y')}</td></tr>
            <tr><td><strong>Total de Trabalhadores</strong></td><td>{req.total_workers}</td></tr>
            <tr><td><strong>Aprovado por</strong></td><td>{req.approver_internal.name if req.approver_internal else 'N/A'}</td></tr>
        </table>
        <p>Por favor aceda ao sistema para alocar o pessoal necessário.</p>
        <p><em>MICD - Maputo Intermodal Container Depot, SA</em></p>
        """
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f'Error sending email to estiva supervisor: {e}')


def notify_requisitor_changes(req):
    """Notify the creator when changes are requested."""
    try:
        msg = Message(
            subject=f'[MICD] Alterações Solicitadas na Requisição - {req.ref_number}',
            recipients=[req.creator.email]
        )
        msg.html = f"""
        <h2>Alterações Solicitadas na Requisição</h2>
        <p>Foram solicitadas alterações à sua requisição.</p>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr><td><strong>Referência</strong></td><td>{req.ref_number}</td></tr>
            <tr><td><strong>Data da Requisição</strong></td><td>{req.requisition_date.strftime('%d/%m/%Y')}</td></tr>
            <tr><td><strong>Notas</strong></td><td>{req.changes_notes or 'Sem notas adicionais'}</td></tr>
        </table>
        <p>Por favor aceda ao sistema para rever e resubmeter a requisição com as alterações necessárias.</p>
        <p><em>MICD - Maputo Intermodal Container Depot, SA</em></p>
        """
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f'Error sending email to requisitor: {e}')


def notify_validator(req):
    """Notify the requisition creator that their request was approved and needs validation."""
    try:
        msg = Message(
            subject=f'[MICD] Requisição Aprovada - Confirme a Recepção - {req.ref_number}',
            recipients=[req.creator.email]
        )
        msg.html = f"""
        <h2>Requisição Aprovada e Alocada</h2>
        <p>A sua requisição foi aprovada e o pessoal alocado. Por favor confirme a recepção no sistema.</p>
        <table border="1" cellpadding="8" cellspacing="0">
            <tr><td><strong>Referência</strong></td><td>{req.ref_number}</td></tr>
            <tr><td><strong>Data da Requisição</strong></td><td>{req.requisition_date.strftime('%d/%m/%Y')}</td></tr>
            <tr><td><strong>Aprovado por</strong></td><td>{req.approver_internal.name if req.approver_internal else 'N/A'}</td></tr>
            <tr><td><strong>Total de Trabalhadores</strong></td><td>{req.total_workers}</td></tr>
        </table>
        <p>Aceda ao sistema, faça o upload do documento entregue pela empresa de estiva e confirme a recepção.</p>
        <p><em>MICD - Maputo Intermodal Container Depot, SA</em></p>
        """
        mail.send(msg)
    except Exception as e:
        current_app.logger.error(f'Error sending email to validator: {e}')
