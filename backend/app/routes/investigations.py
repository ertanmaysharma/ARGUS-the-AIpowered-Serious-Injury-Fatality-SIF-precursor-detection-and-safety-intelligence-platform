import json
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Investigation, Finding, Approval, RiskScore, TimelineEvent, Incident, InvestigationReport
from app.auth.decorators import role_required
from app.utils.audit import log_audit

investigations_bp = Blueprint("investigations", __name__)


@investigations_bp.route("", methods=["GET"])
@jwt_required()
def list_investigations():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    status = request.args.get("status")
    query = Investigation.query
    if status:
        query = query.filter_by(status=status)
    query = query.order_by(Investigation.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    results = []
    for inv in pagination.items:
        d = inv.to_dict()
        if inv.incident:
            d["incident_title"] = inv.incident.title
            d["incident_severity"] = inv.incident.severity
        results.append(d)
    return jsonify({"success": True, "data": {"investigations": results, "total": pagination.total, "page": page, "per_page": per_page, "pages": pagination.pages}})


@investigations_bp.route("/<int:investigation_id>", methods=["GET"])
@jwt_required()
def get_investigation(investigation_id):
    inv = Investigation.query.get_or_404(investigation_id)
    data = inv.to_dict()
    if inv.incident:
        data["incident"] = inv.incident.to_dict()
    from app.models import InvestigationStep
    data["steps"] = [s.to_dict() for s in inv.steps.order_by(InvestigationStep.sort_order).all()]
    data["findings"] = [f.to_dict() for f in inv.findings.all()]
    if inv.risk_score:
        data["risk_score"] = inv.risk_score.to_dict()
    if inv.report:
        data["report"] = inv.report.to_dict()
    data["tool_executions"] = [t.to_dict() for t in inv.tool_executions.all()]
    data["timeline"] = [t.to_dict() for t in inv.timeline_events.order_by(TimelineEvent.sort_order).all()]
    return jsonify({"success": True, "data": data})


@investigations_bp.route("/<int:investigation_id>/stop", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def stop_investigation(investigation_id):
    user_id = int(get_jwt_identity())
    inv = Investigation.query.get_or_404(investigation_id)
    inv.status = "CANCELLED"
    inv.completed_at = datetime.now(timezone.utc)
    db.session.commit()
    log_audit(user_id, "INVESTIGATION_STOPPED", "investigation", inv.id)
    return jsonify({"success": True, "data": inv.to_dict()})


@investigations_bp.route("/<int:investigation_id>/rerun", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def rerun_investigation(investigation_id):
    user_id = int(get_jwt_identity())
    inv = Investigation.query.get_or_404(investigation_id)
    inv.status = "QUEUED"
    inv.progress = 0
    inv.current_step = None
    inv.completed_at = None
    inv.error_message = None
    db.session.commit()
    log_audit(user_id, "INVESTIGATION_RERUN", "investigation", inv.id)
    from app.agents.investigation_agent import run_investigation_async
    run_investigation_async(inv.id)
    return jsonify({"success": True, "data": inv.to_dict()})


@investigations_bp.route("/<int:investigation_id>/timeline", methods=["GET"])
@jwt_required()
def get_timeline(investigation_id):
    inv = Investigation.query.get_or_404(investigation_id)
    events = inv.timeline_events.order_by(TimelineEvent.sort_order).all()
    return jsonify({"success": True, "data": [e.to_dict() for e in events]})


@investigations_bp.route("/<int:investigation_id>/correlations", methods=["GET"])
@jwt_required()
def get_correlations(investigation_id):
    inv = Investigation.query.get_or_404(investigation_id)
    from app.models import Entity, EntityRelationship
    entities = Entity.query.filter_by(incident_id=inv.incident_id).all()
    relationships = EntityRelationship.query.filter(
        db.or_(EntityRelationship.entity_a_id.in_([e.id for e in entities]),
               EntityRelationship.entity_b_id.in_([e.id for e in entities]))
    ).all()
    return jsonify({
        "success": True,
        "data": {
            "entities": [e.to_dict() for e in entities],
            "relationships": [r.to_dict() for r in relationships],
        }
    })


@investigations_bp.route("/<int:investigation_id>/findings", methods=["GET"])
@jwt_required()
def get_findings(investigation_id):
    inv = Investigation.query.get_or_404(investigation_id)
    findings = inv.findings.all()
    return jsonify({"success": True, "data": [f.to_dict() for f in findings]})


@investigations_bp.route("/<int:investigation_id>/report", methods=["GET"])
@jwt_required()
def get_report(investigation_id):
    inv = Investigation.query.get_or_404(investigation_id)
    if not inv.report:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Report not generated yet"}}), 404
    return jsonify({"success": True, "data": inv.report.to_dict()})


@investigations_bp.route("/<int:investigation_id>/approve", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def approve_investigation(investigation_id):
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    inv = Investigation.query.get_or_404(investigation_id)
    findings = inv.findings.all()
    for finding in findings:
        approval = Approval(
            finding_id=finding.id,
            investigation_id=inv.id,
            user_id=user_id,
            decision="APPROVED",
            comments=data.get("comments", ""),
        )
        db.session.add(approval)
        finding.status = "CONFIRMED"
    inv.status = "COMPLETED"
    inv.completed_at = datetime.now(timezone.utc)
    if inv.report:
        inv.report.human_review_status = "APPROVED"
    if inv.incident:
        inv.incident.status = "APPROVED"
    db.session.commit()
    log_audit(user_id, "INVESTIGATION_APPROVED", "investigation", inv.id)
    return jsonify({"success": True, "data": inv.to_dict()})


@investigations_bp.route("/<int:investigation_id>/reject", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def reject_investigation(investigation_id):
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    inv = Investigation.query.get_or_404(investigation_id)
    inv.status = "COMPLETED"
    inv.completed_at = datetime.now(timezone.utc)
    if inv.report:
        inv.report.human_review_status = "REJECTED"
    if inv.incident:
        inv.incident.status = "REJECTED"
    db.session.commit()
    log_audit(user_id, "INVESTIGATION_REJECTED", "investigation", inv.id)
    return jsonify({"success": True, "data": inv.to_dict()})


@investigations_bp.route("/<int:investigation_id>/findings/<int:finding_id>/approve", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def approve_finding(investigation_id, finding_id):
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    finding = Finding.query.get_or_404(finding_id)
    approval = Approval(
        finding_id=finding.id,
        investigation_id=investigation_id,
        user_id=user_id,
        decision=data.get("decision", "APPROVED"),
        comments=data.get("comments", ""),
    )
    finding.status = data.get("status", "CONFIRMED")
    db.session.add(approval)
    db.session.commit()
    log_audit(user_id, "FINDING_APPROVED", "finding", finding.id)
    return jsonify({"success": True, "data": finding.to_dict()})
