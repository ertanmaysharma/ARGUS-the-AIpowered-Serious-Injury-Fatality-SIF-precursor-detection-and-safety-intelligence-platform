from flask import request
from app.extensions import db
from app.models import AuditLog


def log_audit(user_id, action, resource_type=None, resource_id=None, details=None):
    ip = request.remote_addr if request else None
    log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip,
    )
    db.session.add(log)
    db.session.commit()
