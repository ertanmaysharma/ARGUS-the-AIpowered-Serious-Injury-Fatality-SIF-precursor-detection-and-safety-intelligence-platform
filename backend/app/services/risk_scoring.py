import json
import logging
from app.extensions import db
from app.models import RiskScore, Event, Evidence, Entity, Finding

logger = logging.getLogger(__name__)


class RiskScoringService:
    """Transparent risk scoring engine."""

    def calculate_risk(self, incident_id, investigation_id):
        """Calculate risk score for an investigation."""
        factors = []
        score = 0

        # Factor: severity of incident
        from app.models import Incident
        incident = Incident.query.get(incident_id)
        severity_scores = {"LOW": 10, "MEDIUM": 25, "HIGH": 40, "CRITICAL": 55}
        sev = severity_scores.get(incident.severity if incident else "MEDIUM", 25)
        score += sev
        factors.append({
            "factor": "Incident Severity",
            "description": f"Incident severity: {incident.severity if incident else 'MEDIUM'}",
            "impact": sev,
            "details": incident.severity if incident else "MEDIUM",
        })

        # Factor: number of evidence items
        evidence_count = Evidence.query.filter_by(incident_id=incident_id).count()
        ev_score = min(evidence_count * 5, 20)
        score += ev_score
        factors.append({
            "factor": "Evidence Strength",
            "description": f"{evidence_count} evidence items collected",
            "impact": ev_score,
            "details": f"{evidence_count} items",
        })

        # Factor: number of events
        event_count = Event.query.filter_by(incident_id=incident_id).count()
        ev_factor = min(event_count * 3, 15)
        score += ev_factor
        factors.append({
            "factor": "Event Count",
            "description": f"{event_count} correlated events identified",
            "impact": ev_factor,
            "details": f"{event_count} events",
        })

        # Factor: entity count
        entity_count = Entity.query.filter_by(incident_id=incident_id).count()
        ent_score = min(entity_count * 3, 10)
        score += ent_score
        factors.append({
            "factor": "Entity Involvement",
            "description": f"{entity_count} entities involved",
            "impact": ent_score,
            "details": f"{entity_count} entities",
        })

        # Factor: findings
        finding_count = Finding.query.filter_by(investigation_id=investigation_id).count()
        find_score = min(finding_count * 5, 15)
        score += find_score
        factors.append({
            "factor": "Findings Count",
            "description": f"{finding_count} findings generated",
            "impact": find_score,
            "details": f"{finding_count} findings",
        })

        score = min(score, 100)

        if score >= 76:
            severity = "CRITICAL"
        elif score >= 51:
            severity = "HIGH"
        elif score >= 26:
            severity = "MEDIUM"
        else:
            severity = "LOW"

        explanation = f"Risk Score: {score}/100 ({severity}). "
        explanation += "Factors: " + "; ".join(f"{f['factor']} (+{f['impact']})" for f in factors)

        risk = RiskScore(
            investigation_id=investigation_id,
            score=score,
            severity=severity,
            factors=json.dumps(factors),
            explanation=explanation,
        )
        db.session.add(risk)
        db.session.commit()
        return risk
