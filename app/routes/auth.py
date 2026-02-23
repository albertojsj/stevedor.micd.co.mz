from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from app.models import User
from app import db
from app.utils.audit import log_action

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def _get_serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('req.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(email=email, active=True).first()

        if user and user.check_password(password):
            login_user(user, remember=bool(remember))
            log_action(
                action='auth.login',
                category='autenticacao',
                description=f'Utilizador "{user.name}" ({user.email}) iniciou sessão.',
                target_type='User', target_id=user.id, target_ref=user.email
            )
            next_page = request.args.get('next')
            flash(f'Bem-vindo, {user.name}!', 'success')
            return redirect(next_page or url_for('req.dashboard'))
        else:
            flash('Email ou password incorretos.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/set-lang/<lang>')
def set_lang(lang):
    if lang in ('pt', 'en'):
        session['lang'] = lang
    return redirect(request.referrer or url_for('req.dashboard'))


@auth_bp.route('/logout')
@login_required
def logout():
    log_action(
        action='auth.logout',
        category='autenticacao',
        description=f'Utilizador "{current_user.name}" ({current_user.email}) terminou sessão.',
        target_type='User', target_id=current_user.id, target_ref=current_user.email
    )
    logout_user()
    flash('Sessão terminada com sucesso.', 'info')
    return redirect(url_for('auth.login'))


# ─── Forgot Password ────────────────────────────────────────────────────────

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('req.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        user = User.query.filter_by(active=True).filter(
            db.func.lower(User.email) == email
        ).first()

        # Always show success message (no user enumeration)
        if user:
            try:
                s = _get_serializer()
                token = s.dumps(user.email, salt='password-reset')
                from app.utils.email_service import send_password_reset_email
                send_password_reset_email(user, token)
            except Exception as e:
                current_app.logger.error(f'Password reset email error: {e}')

        flash('Se o email existir no sistema, receberá um link de recuperação em breve.', 'info')
        return redirect(url_for('auth.forgot_password'))

    return render_template('auth/forgot_password.html')


# ─── Reset Password ─────────────────────────────────────────────────────────

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('req.dashboard'))

    s = _get_serializer()
    try:
        # Token valid for 1 hour (3600 seconds)
        email = s.loads(token, salt='password-reset', max_age=3600)
    except SignatureExpired:
        flash('O link de recuperação expirou. Por favor solicite um novo.', 'danger')
        return redirect(url_for('auth.forgot_password'))
    except BadSignature:
        flash('Link de recuperação inválido.', 'danger')
        return redirect(url_for('auth.forgot_password'))

    user = User.query.filter_by(email=email, active=True).first()
    if not user:
        flash('Utilizador não encontrado.', 'danger')
        return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if len(password) < 8:
            flash('A password deve ter pelo menos 8 caracteres.', 'danger')
            return render_template('auth/reset_password.html', token=token)

        if password != confirm:
            flash('As passwords não coincidem.', 'danger')
            return render_template('auth/reset_password.html', token=token)

        user.set_password(password)
        db.session.commit()
        log_action(
            action='auth.password_reset',
            category='autenticacao',
            description=f'Password do utilizador "{user.name}" ({user.email}) foi redefinida.',
            target_type='User', target_id=user.id, target_ref=user.email
        )
        flash('Password alterada com sucesso. Pode fazer login com a nova password.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/reset_password.html', token=token)
