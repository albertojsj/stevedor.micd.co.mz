import os
from flask import Flask, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate

db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()
migrate = Migrate()


def create_app():
    app = Flask(__name__)

    # Configuration
    # SECRET_KEY is generated automatically by Render (render.yaml: generateValue: true).
    # Falls back to a dev-only value; never deploy with this fallback.
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-only-insecure-key-do-not-use-in-prod')

    # Database — fix Heroku/Railway "postgres://" -> "postgresql://" prefix
    db_url = os.environ.get('DATABASE_URL', 'sqlite:///stevedore.db')
    if db_url.startswith('postgres://'):
        db_url = db_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # PostgreSQL connection pool settings (ignored for SQLite)
    if 'postgresql' in db_url:
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'pool_size': 5,
            'max_overflow': 10,
            'pool_pre_ping': True,
            'pool_recycle': 1800,
        }

    # Mail configuration
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', '')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', '')
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@micd.co.mz')

    # Company config
    app.config['COMPANY_NAME'] = 'MICD - Maputo Intermodal Container Depot, SA'

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor faça login para aceder a esta página.'
    login_manager.login_message_category = 'warning'

    # Translation context processor — injects t() and lang into every template
    from app.utils.translations import make_translator

    @app.context_processor
    def inject_i18n():
        lang = session.get('lang', 'pt')
        return {'t': make_translator(lang), 'lang': lang}

    with app.app_context():
        from app.models import (User, Division, Requisition, RequisitionItem,
                                StaffMember, AuditLog)

        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))

        db.create_all()

        from app.utils.seed import seed_initial_data
        seed_initial_data()

        from app.routes.auth import auth_bp
        from app.routes.requisitions import req_bp
        from app.routes.admin import admin_bp
        from app.routes.reports import reports_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(req_bp)
        app.register_blueprint(admin_bp)
        app.register_blueprint(reports_bp)

    return app
