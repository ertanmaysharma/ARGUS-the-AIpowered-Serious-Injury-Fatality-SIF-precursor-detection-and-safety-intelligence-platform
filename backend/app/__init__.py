import os
from flask import Flask
from app.config import config_map
from app.extensions import db, migrate, jwt, cors


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map["development"]))

    # Ensure upload/report dirs exist
    os.makedirs(app.config.get("UPLOAD_FOLDER", "uploads"), exist_ok=True)
    os.makedirs(app.config.get("REPORT_FOLDER", "reports"), exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, origins=app.config.get("CORS_ORIGINS", ["http://localhost:5173"]))


    from app.routes.auth import auth_bp
    from app.routes.incidents import incidents_bp
    from app.routes.investigations import investigations_bp
    from app.routes.evidence import evidence_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.audit import audit_bp
    from app.routes.notifications import notifications_bp
    from app.routes.documents import documents_bp
    from app.routes.users import users_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(incidents_bp, url_prefix="/api/incidents")
    app.register_blueprint(investigations_bp, url_prefix="/api/investigations")
    app.register_blueprint(evidence_bp, url_prefix="/api/evidence")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(audit_bp, url_prefix="/api/audit-logs")
    app.register_blueprint(notifications_bp, url_prefix="/api/notifications")
    app.register_blueprint(documents_bp, url_prefix="/api/documents")
    app.register_blueprint(users_bp, url_prefix="/api/users")

    from app.routes.health import health_bp
    app.register_blueprint(health_bp, url_prefix="/api")

    from app.utils.error_handlers import register_error_handlers
    register_error_handlers(app)

    return app
