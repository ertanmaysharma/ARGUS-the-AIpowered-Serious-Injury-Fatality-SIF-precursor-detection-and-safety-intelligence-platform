import json
import logging
import threading
from datetime import datetime, timezone
from app.extensions import db
from app.models import (
    Investigation, InvestigationStep, Incident, Evidence, Event, Entity,
    Finding, InvestigationReport, ObjectDetection
)
from app.ai.llm_service import LLMService
from app.vision.vision_service import VisionService
from app.rag.rag_service import RAGService
from app.correlation.correlation_service import CorrelationService
from app.services.risk_scoring import RiskScoringService
from app.utils.audit import log_audit

logger = logging.getLogger(__name__)

llm = LLMService()
vision = VisionService()
rag = RAGService()
correlation = CorrelationService()
risk_service = RiskScoringService()


def run_investigation_async(investigation_id):
    """Run investigation in background thread."""
    thread = threading.Thread(target=_run_investigation, args=(investigation_id,), daemon=True)
    thread.start()


def _run_investigation(investigation_id):
    """Execute the full investigation pipeline."""
    with db.session.begin():
        inv = Investigation.query.get(investigation_id)
        if not inv:
            return
        inv.status = "RUNNING"
        inv.started_at = datetime.now(timezone.utc)
        db.session.commit()

    steps_def = [
        ("Incident received", "collect_video_evidence", "Gathering incident details"),
        ("Evidence collected", "search_logs", "Searching related logs and records"),
        ("Logs analyzed", "search_rag", "Retrieving historical context via RAG"),
        ("RAG context retrieved", "analyze_video", "Processing video evidence with computer vision"),
        ("Video analyzed", "detect_objects", "Detecting objects and persons"),
        ("Objects detected", "correlate_events", "Correlating events across sources"),
        ("Events correlated", "calculate_risk", "Computing risk score"),
        ("Risk calculated", "generate_findings", "Generating AI findings"),
        ("Findings generated", "generate_report", "Compiling investigation report"),
    ]

    try:
        inv = Investigation.query.get(investigation_id)
        incident = Incident.query.get(inv.incident_id)
        evidence_items = Evidence.query.filter_by(incident_id=inv.incident_id).all()
        evidence_dicts = [e.to_dict() for e in evidence_items]
        incident_dict = incident.to_dict()

        for i, (step_name, tool_name, description) in enumerate(steps_def):
            inv = Investigation.query.get(investigation_id)
            if inv.status == "CANCELLED":
                return

            inv.current_step = step_name
            inv.progress = int(((i + 1) / len(steps_def)) * 100)
            db.session.commit()

            step = InvestigationStep(
                investigation_id=investigation_id,
                step_name=step_name,
                step_type=tool_name,
                status="RUNNING",
                tool_name=tool_name,
                started_at=datetime.now(timezone.utc),
                sort_order=i,
            )
            db.session.add(step)
            db.session.commit()

            result = _execute_tool(tool_name, inv, incident, evidence_items)

            step.status = "COMPLETED"
            step.completed_at = datetime.now(timezone.utc)
            step.result_summary = str(result)[:500] if result else "Done"
            db.session.commit()

        # Final steps - generate findings, risk, report
        _generate_findings(investigation_id, incident, evidence_dicts)
        _calculate_risk(investigation_id, incident)
        _generate_report(investigation_id, incident, evidence_dicts)

        inv = Investigation.query.get(investigation_id)
        inv.status = "COMPLETED"
        inv.completed_at = datetime.now(timezone.utc)
        inv.progress = 100
        inv.current_step = "Investigation Complete"
        inv.reasoning_summary = "ARGUS successfully completed autonomous investigation. Multiple evidence sources were correlated and analyzed."
        incident.status = "AWAITING_REVIEW"
        db.session.commit()

    except Exception as e:
        logger.error(f"Investigation {investigation_id} failed: {e}")
        inv = Investigation.query.get(investigation_id)
        if inv:
            inv.status = "FAILED"
            inv.error_message = str(e)
            db.session.commit()


def _execute_tool(tool_name, investigation, incident, evidence_items):
    """Execute a specific investigation tool."""
    if tool_name == "collect_video_evidence":
        # Process any video evidence
        for ev in evidence_items:
            if ev.evidence_type == "video" and ev.file_path:
                detections = vision.process_video(ev.file_path)
                for det in detections:
                    od = ObjectDetection(
                        evidence_id=ev.id,
                        object_class=det["object_class"],
                        confidence=det["confidence"],
                        frame_number=det.get("frame_number"),
                        frame_timestamp=det.get("frame_timestamp"),
                        bbox_x=det.get("bbox", {}).get("x"),
                        bbox_y=det.get("bbox", {}).get("y"),
                        bbox_width=det.get("bbox", {}).get("width"),
                        bbox_height=det.get("bbox", {}).get("height"),
                    )
                    db.session.add(od)
                ev.processing_status = "COMPLETED"
        db.session.commit()
        return {"detections": len(evidence_items)}

    elif tool_name == "search_logs":
        # Create demo log events
        events_data = [
            {"event_type": "ACCESS_ATTEMPT", "title": "Badge reader activation", "description": "Badge 7842 used at Zone B entrance", "source": "access_control", "severity": "MEDIUM"},
            {"event_type": "DOOR_OPEN", "title": "Restricted door opened", "description": "Zone B door opened after badge scan", "source": "access_control", "severity": "HIGH"},
            {"event_type": "ALERT", "title": "Security alert triggered", "description": "Motion detected in restricted area after hours", "source": "motion_sensor", "severity": "HIGH"},
        ]
        base_time = datetime.now(timezone.utc)
        for i, ed in enumerate(events_data):
            event = Event(
                incident_id=incident.id,
                investigation_id=investigation.id,
                event_type=ed["event_type"],
                title=ed["title"],
                description=ed["description"],
                timestamp=base_time,
                source=ed["source"],
                severity=ed["severity"],
            )
            db.session.add(event)
        db.session.commit()
        return {"events_created": len(events_data)}

    elif tool_name == "search_rag":
        context = rag.retrieve_context("unauthorized access restricted area badge")
        return {"context_items": len(context)}

    elif tool_name == "analyze_video":
        result = llm.analyze_evidence(
            {"items": [e.to_dict() for e in evidence_items[:5]]},
            incident.to_dict()
        )
        return result

    elif tool_name == "detect_objects":
        # Already processed in collect_video_evidence
        total = sum(e.detections.count() for e in evidence_items)
        return {"total_detections": total}

    elif tool_name == "correlate_events":
        # Create entities
        person = Entity(incident_id=incident.id, entity_type="person", entity_value="unidentified_person", entity_name="CCTV Subject")
        badge = Entity(incident_id=incident.id, entity_type="badge", entity_value="7842", entity_name="Badge 7842")
        zone = Entity(incident_id=incident.id, entity_type="location", entity_value="zone_b", entity_name="Restricted Zone B")
        db.session.add_all([person, badge, zone])
        db.session.commit()
        return correlation.correlate_events(incident.id, investigation.id)

    elif tool_name == "calculate_risk":
        risk = risk_service.calculate_risk(incident.id, investigation.id)
        return risk.to_dict() if risk else {}

    elif tool_name == "generate_findings":
        return {"status": "deferred"}

    elif tool_name == "generate_report":
        return {"status": "deferred"}

    return {}


def _generate_findings(investigation_id, incident, evidence_dicts):
    """Generate AI findings."""
    findings_data = llm.generate_findings(incident.to_dict(), evidence_dicts, [])
    if isinstance(findings_data, list):
        for fd in findings_data:
            finding = Finding(
                investigation_id=investigation_id,
                title=fd.get("title", "Finding"),
                description=fd.get("description", ""),
                confidence=fd.get("confidence", 0.5),
                status=fd.get("status", "POSSIBLE"),
                evidence_refs=json.dumps(fd.get("evidence_refs", [])),
                reasoning=fd.get("reasoning", ""),
            )
            db.session.add(finding)
    db.session.commit()


def _calculate_risk(investigation_id, incident):
    """Calculate risk score (may already be done in tool execution)."""
    from app.models import RiskScore
    if not RiskScore.query.filter_by(investigation_id=investigation_id).first():
        risk_service.calculate_risk(incident.id, investigation_id)


def _generate_report(investigation_id, incident, evidence_dicts):
    """Generate investigation report."""
    inv = Investigation.query.get(investigation_id)
    findings = [f.to_dict() for f in inv.findings.all()]
    risk = inv.risk_score
    timeline = [t.to_dict() for t in inv.timeline_events.order_by().all()]

    report_data = llm.generate_report(
        {"incident_id": incident.id, "investigation_id": investigation_id},
        findings, timeline, risk.score if risk else 0
    )

    report = InvestigationReport(
        investigation_id=investigation_id,
        title=report_data.get("title", "Investigation Report"),
        executive_summary=report_data.get("executive_summary", ""),
        incident_overview=report_data.get("incident_overview", ""),
        timeline_section=report_data.get("timeline_section", ""),
        evidence_collected=report_data.get("evidence_collected", ""),
        evidence_correlation=report_data.get("evidence_correlation", ""),
        entities_involved=report_data.get("entities_involved", ""),
        key_findings=report_data.get("key_findings", ""),
        risk_assessment=report_data.get("risk_assessment", ""),
        confidence_level=report_data.get("confidence_level", ""),
        recommended_actions=report_data.get("recommended_actions", ""),
        evidence_references=json.dumps(report_data.get("evidence_references", [])),
    )
    db.session.add(report)
    db.session.commit()
