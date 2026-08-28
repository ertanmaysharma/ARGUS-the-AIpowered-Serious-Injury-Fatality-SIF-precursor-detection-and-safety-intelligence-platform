import json
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Incident, Investigation, Evidence
from app.auth.decorators import role_required
from app.utils.audit import log_audit

incidents_bp = Blueprint("incidents", __name__)


@incidents_bp.route("", methods=["GET"])
@jwt_required()
def list_incidents():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    severity = request.args.get("severity")
    status = request.args.get("status")
    search = request.args.get("search", "")
    assigned_to = request.args.get("assigned_to", type=int)

    query = Incident.query
    if severity:
        query = query.filter_by(severity=severity)
    if status:
        query = query.filter_by(status=status)
    if assigned_to:
        query = query.filter_by(assigned_to=assigned_to)
    if search:
        query = query.filter(
            db.or_(Incident.title.ilike(f"%{search}%"), Incident.description.ilike(f"%{search}%"))
        )

    query = query.order_by(Incident.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "success": True,
        "data": {
            "incidents": [i.to_dict() for i in pagination.items],
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages,
        }
    })


@incidents_bp.route("", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR", "ANALYST")
def create_incident():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "Title is required"}}), 400

    incident = Incident(
        title=data["title"],
        description=data.get("description", ""),
        severity=data.get("severity", "MEDIUM"),
        status="NEW",
        location=data.get("location", ""),
        source=data.get("source", ""),
        tags=json.dumps(data.get("tags", [])),
        created_by=user_id,
        assigned_to=data.get("assigned_to"),
    )
    db.session.add(incident)
    db.session.commit()
    log_audit(user_id, "INCIDENT_CREATED", "incident", incident.id)
    return jsonify({"success": True, "data": incident.to_dict()}), 201


@incidents_bp.route("/<int:incident_id>", methods=["GET"])
@jwt_required()
def get_incident(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    data = incident.to_dict()
    data["evidence"] = [e.to_dict() for e in incident.evidence_items.limit(20)]
    investigations = Investigation.query.filter_by(incident_id=incident_id).order_by(Investigation.created_at.desc()).all()
    data["investigations"] = [inv.to_dict() for inv in investigations]
    return jsonify({"success": True, "data": data})


@incidents_bp.route("/<int:incident_id>", methods=["PUT"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR", "ANALYST")
def update_incident(incident_id):
    user_id = int(get_jwt_identity())
    incident = Incident.query.get_or_404(incident_id)
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No data provided"}}), 400

    for field in ["title", "description", "severity", "status", "location", "source", "assigned_to"]:
        if field in data:
            setattr(incident, field, data[field])
    if "tags" in data:
        incident.tags = json.dumps(data["tags"])

    db.session.commit()
    log_audit(user_id, "INCIDENT_UPDATED", "incident", incident.id)
    return jsonify({"success": True, "data": incident.to_dict()})


@incidents_bp.route("/<int:incident_id>", methods=["DELETE"])
@jwt_required()
@role_required("ADMIN")
def delete_incident(incident_id):
    user_id = int(get_jwt_identity())
    incident = Incident.query.get_or_404(incident_id)
    db.session.delete(incident)
    db.session.commit()
    log_audit(user_id, "INCIDENT_DELETED", "incident", incident_id)
    return jsonify({"success": True, "data": {"message": "Incident deleted"}})


@incidents_bp.route("/<int:incident_id>/investigate", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def start_investigation(incident_id):
    user_id = int(get_jwt_identity())
    incident = Incident.query.get_or_404(incident_id)

    investigation = Investigation(
        incident_id=incident_id,
        status="QUEUED",
        created_by=user_id,
    )
    db.session.add(investigation)
    incident.status = "INVESTIGATING"
    db.session.commit()

    log_audit(user_id, "INVESTIGATION_STARTED", "investigation", investigation.id)

    from app.agents.investigation_agent import run_investigation_async
    run_investigation_async(investigation.id)

    return jsonify({"success": True, "data": investigation.to_dict()}), 201
