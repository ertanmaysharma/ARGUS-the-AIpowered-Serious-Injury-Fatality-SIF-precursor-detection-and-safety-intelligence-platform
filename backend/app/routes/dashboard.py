from datetime import datetime, timezone, timedelta
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from app.extensions import db
from app.models import Incident, Investigation, Evidence, Finding, RiskScore

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_dashboard_stats():
    total_incidents = Incident.query.count()
    active_investigations = Investigation.query.filter(Investigation.status.in_(["QUEUED", "RUNNING", "WAITING_FOR_EVIDENCE"])).count()
    critical_incidents = Incident.query.filter_by(severity="CRITICAL").filter(Incident.status != "RESOLVED").count()
    awaiting_review = Investigation.query.filter_by(status="COMPLETED").join(Incident).filter(Incident.status == "AWAITING_REVIEW").count()
    evidence_processed = Evidence.query.filter_by(processing_status="COMPLETED").count()
    high_risk = RiskScore.query.filter(RiskScore.score >= 51).count()
    total_investigations = Investigation.query.count()
    completed_investigations = Investigation.query.filter_by(status="COMPLETED").count()

    avg_time = 0
    completed = Investigation.query.filter(Investigation.started_at.isnot(None), Investigation.completed_at.isnot(None)).all()
    if completed:
        times = [(i.completed_at - i.started_at).total_seconds() for i in completed if i.completed_at and i.started_at]
        if times:
            avg_time = sum(times) / len(times)

    # Incidents over time (last 30 days)
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    daily_incidents = db.session.query(
        func.date(Incident.created_at).label("date"),
        func.count(Incident.id).label("count")
    ).filter(Incident.created_at >= thirty_days_ago).group_by(func.date(Incident.created_at)).order_by(func.date(Incident.created_at)).all()

    # Severity distribution
    severity_dist = db.session.query(Incident.severity, func.count(Incident.id)).group_by(Incident.severity).all()

    # Investigation status distribution
    inv_status_dist = db.session.query(Investigation.status, func.count(Investigation.id)).group_by(Investigation.status).all()

    # Evidence source distribution
    evidence_dist = db.session.query(Evidence.source_type, func.count(Evidence.id)).group_by(Evidence.source_type).all()

    # Recent investigations
    recent = Investigation.query.order_by(Investigation.created_at.desc()).limit(5).all()
    recent_list = []
    for inv in recent:
        d = inv.to_dict()
        if inv.incident:
            d["incident_title"] = inv.incident.title
            d["incident_severity"] = inv.incident.severity
        recent_list.append(d)

    return jsonify({
        "success": True,
        "data": {
            "total_incidents": total_incidents,
            "active_investigations": active_investigations,
            "critical_incidents": critical_incidents,
            "awaiting_review": awaiting_review,
            "evidence_processed": evidence_processed,
            "high_risk_incidents": high_risk,
            "total_investigations": total_investigations,
            "completed_investigations": completed_investigations,
            "avg_investigation_time_seconds": round(avg_time, 1),
            "incidents_over_time": [{"date": str(d.date), "count": d.count} for d in daily_incidents],
            "severity_distribution": [{"severity": s, "count": c} for s, c in severity_dist],
            "investigation_status_distribution": [{"status": s, "count": c} for s, c in inv_status_dist],
            "evidence_source_distribution": [{"source": s, "count": c} for s, c in evidence_dist],
            "recent_investigations": recent_list,
        }
    })
