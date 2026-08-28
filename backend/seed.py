"""Seed database with demo data for ARGUS."""
import os
import sys
import json
import random
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.extensions import db
from app.models import (
    Role, User, Incident, Investigation, InvestigationStep, Evidence, ObjectDetection,
    Event, Entity, EntityRelationship, TimelineEvent, Finding, RiskScore,
    InvestigationReport, Approval, AuditLog, Notification, Document, ToolExecution,
)


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Roles
        roles = {}
        for name, desc in [
            ("ADMIN", "Full system access"),
            ("INVESTIGATOR", "Create and manage investigations"),
            ("ANALYST", "View and analyze incidents"),
            ("VIEWER", "Read-only access"),
        ]:
            r = Role(name=name, description=desc)
            db.session.add(r)
            db.session.flush()
            roles[name] = r

        # Users
        users = {}
        user_data = [
            ("admin@example.com", "admin", "Admin", "User", "ADMIN"),
            ("investigator@example.com", "investigator", "Sarah", "Chen", "INVESTIGATOR"),
            ("analyst@example.com", "analyst", "Marcus", "Rodriguez", "ANALYST"),
            ("viewer@example.com", "viewer", "Alex", "Kim", "VIEWER"),
        ]
        for email, uname, first, last, role in user_data:
            u = User(email=email, username=uname, first_name=first, last_name=last, role_id=roles[role].id)
            u.set_password("password123")
            db.session.add(u)
            db.session.flush()
            users[uname] = u

        now = datetime.now(timezone.utc)

        # Documents for RAG
        docs = [
            Document(
                title="Security Policy - Restricted Area Access",
                content="All personnel must badge in before entering restricted areas. Access logs are maintained for audit purposes. Unauthorized access triggers immediate security response and investigation. Zone B requires Level 3 clearance. Badge sharing is strictly prohibited.",
                doc_type="policy",
                source="Security Policy Manual v3.2",
                uploaded_by=users["admin"].id,
                indexed=True,
                chunk_count=2,
            ),
            Document(
                title="Incident Response Procedure",
                content="When a security incident is detected: 1) Contain the threat. 2) Preserve evidence. 3) Notify security team. 4) Initiate investigation. 5) Document all findings. 6) Generate report. 7) Implement corrective actions. Timeline: Critical incidents must be responded to within 15 minutes.",
                doc_type="procedure",
                source="IR Procedures Manual",
                uploaded_by=users["admin"].id,
                indexed=True,
                chunk_count=2,
            ),
            Document(
                title="Previous Incident: Unauthorized Badge Usage",
                content="On 2024-01-15, badge 7842 was used to access restricted area Zone B at 23:15 by an individual not matching the badge owner's photo. Investigation revealed the badge was shared between two employees. Corrective action: Badge re-issued, employees retrained.",
                doc_type="incident",
                source="Historical Incident #2024-0042",
                uploaded_by=users["investigator"].id,
                indexed=True,
                chunk_count=1,
            ),
            Document(
                title="CCTV Monitoring Guidelines",
                content="Camera feeds should be monitored for: unauthorized persons, after-hours access, tailgating, package theft, suspicious behavior. When anomalies are detected, immediately create an incident and begin investigation. Priority cameras: Zone A (main entrance), Zone B (restricted), parking garage.",
                doc_type="procedure",
                source="CCTV Operations Guide",
                uploaded_by=users["admin"].id,
                indexed=True,
                chunk_count=1,
            ),
        ]
        db.session.add_all(docs)
        db.session.flush()

        # Incidents
        incidents_data = [
            {"title": "Unauthorized Person in Restricted Zone B", "description": "CCTV detected an unidentified person entering restricted Zone B at 22:41. Badge reader logged badge 7842 2 seconds later.", "severity": "HIGH", "status": "AWAITING_REVIEW", "location": "Zone B - Restricted Area", "source": "CCTV System"},
            {"title": "After-Hours Server Room Access", "description": "Access log shows badge 3291 used to enter server room at 02:15 AM. No authorized after-hours access was scheduled.", "severity": "CRITICAL", "status": "INVESTIGATING", "location": "Building C - Server Room", "source": "Access Control"},
            {"title": "Suspicious Network Activity", "description": "SIEM detected unusual data transfer patterns from workstation WS-4412. Large data volumes to external IP.", "severity": "HIGH", "status": "NEW", "location": "Building A - Floor 3", "source": "SIEM"},
            {"title": "Tailgating Detected at Main Entrance", "description": "CCTV analysis detected an individual following an authorized employee through the main entrance without badge scan.", "severity": "MEDIUM", "status": "RESOLVED", "location": "Main Entrance - Building A", "source": "CCTV Analytics"},
            {"title": "Failed Badge Attempts at Executive Floor", "description": "Badge reader recorded 5 failed access attempts at executive floor elevator within 3 minutes.", "severity": "MEDIUM", "status": "NEW", "location": "Building A - Executive Floor", "source": "Access Control"},
            {"title": "Motion Detection in Empty Warehouse", "description": "After-hours motion sensors triggered in Warehouse 3. No cleaning or maintenance staff were scheduled.", "severity": "HIGH", "status": "NEW", "location": "Warehouse 3", "source": "Motion Sensors"},
        ]
        incidents = []
        for i, idata in enumerate(incidents_data):
            inc = Incident(
                title=idata["title"],
                description=idata["description"],
                severity=idata["severity"],
                status=idata["status"],
                location=idata["location"],
                source=idata["source"],
                tags=json.dumps(["automated", "surveillance"] if i < 2 else ["manual"]),
                created_by=users["investigator"].id if i < 2 else users["analyst"].id,
                assigned_to=users["investigator"].id if i < 2 else None,
                created_at=now - timedelta(days=random.randint(0, 7), hours=random.randint(0, 23)),
            )
            db.session.add(inc)
            db.session.flush()
            incidents.append(inc)

        # Investigation for first incident
        inv = Investigation(
            incident_id=incidents[0].id,
            status="COMPLETED",
            progress=100,
            current_step="Investigation Complete",
            created_by=users["investigator"].id,
            started_at=now - timedelta(hours=2),
            completed_at=now - timedelta(hours=1),
            reasoning_summary="ARGUS correlated CCTV footage with access logs and historical records. Strong evidence supports unauthorized access conclusion.",
        )
        db.session.add(inv)
        db.session.flush()

        # Investigation steps
        steps_data = [
            ("Incident received", "collect_video_evidence", "COMPLETED"),
            ("Evidence collected", "search_logs", "COMPLETED"),
            ("Logs analyzed", "search_rag", "COMPLETED"),
            ("RAG context retrieved", "analyze_video", "COMPLETED"),
            ("Video analyzed", "detect_objects", "COMPLETED"),
            ("Objects detected", "correlate_events", "COMPLETED"),
            ("Events correlated", "calculate_risk", "COMPLETED"),
            ("Risk calculated", "generate_findings", "COMPLETED"),
            ("Findings generated", "generate_report", "COMPLETED"),
        ]
        for i, (name, tool, status) in enumerate(steps_data):
            step = InvestigationStep(
                investigation_id=inv.id,
                step_name=name,
                step_type=tool,
                status=status,
                tool_name=tool,
                started_at=now - timedelta(hours=2, minutes=30 - i * 3),
                completed_at=now - timedelta(hours=2, minutes=28 - i * 3),
                result_summary=f"Step completed: {name}",
                sort_order=i,
            )
            db.session.add(step)

        # Evidence
        ev_data = [
            {"title": "CCTV Recording - Zone B", "source_type": "CCTV", "evidence_type": "video", "filename": "cctv_zone_b_2241.mp4", "processing_status": "COMPLETED", "confidence_score": 0.92},
            {"title": "Access Control Log", "source_type": "LOG", "evidence_type": "log", "filename": "access_log_2024.txt", "processing_status": "COMPLETED", "confidence_score": 0.95},
            {"title": "Zone B Camera Snapshot", "source_type": "CCTV", "evidence_type": "image", "filename": "snapshot_22_41_03.jpg", "processing_status": "COMPLETED", "confidence_score": 0.88},
        ]
        evidence_items = []
        for ed in ev_data:
            ev = Evidence(
                incident_id=incidents[0].id,
                investigation_id=inv.id,
                title=ed["title"],
                source_type=ed["source_type"],
                evidence_type=ed["evidence_type"],
                filename=ed["filename"],
                processing_status=ed["processing_status"],
                confidence_score=ed["confidence_score"],
                uploaded_by=users["investigator"].id,
                timestamp=now - timedelta(hours=3),
            )
            db.session.add(ev)
            db.session.flush()
            evidence_items.append(ev)

        # Object detections
        detections_data = [
            ("person", 0.94, 1, 3.0),
            ("person", 0.87, 15, 5.0),
            ("car", 0.91, 30, 10.0),
            ("person", 0.96, 60, 20.0),
            ("backpack", 0.78, 60, 20.0),
        ]
        for cls, conf, frame, ts in detections_data:
            od = ObjectDetection(
                evidence_id=evidence_items[0].id,
                object_class=cls,
                confidence=conf,
                frame_number=frame,
                frame_timestamp=ts,
                bbox_x=random.uniform(50, 500),
                bbox_y=random.uniform(50, 300),
                bbox_width=random.uniform(80, 200),
                bbox_height=random.uniform(150, 400),
            )
            db.session.add(od)

        # Events
        events_data = [
            ("ACCESS_ATTEMPT", "Badge reader activation", "Badge 7842 used at Zone B entrance", "access_control", "MEDIUM"),
            ("DOOR_OPEN", "Restricted door opened", "Zone B door opened after badge scan", "access_control", "HIGH"),
            ("ALERT", "Security alert triggered", "Motion detected in restricted area after hours", "motion_sensor", "HIGH"),
            ("CCTV_DETECTION", "Person detected", "Camera 7 detected person at 22:40:58", "cctv", "MEDIUM"),
            ("CCTV_DETECTION", "Restricted zone entry", "Person entered restricted area at 22:41:03", "cctv", "HIGH"),
        ]
        for i, (etype, title, desc, source, sev) in enumerate(events_data):
            event = Event(
                incident_id=incidents[0].id,
                investigation_id=inv.id,
                event_type=etype,
                title=title,
                description=desc,
                timestamp=now - timedelta(hours=3) + timedelta(seconds=i * 5),
                source=source,
                severity=sev,
            )
            db.session.add(event)

        # Entities
        person = Entity(incident_id=incidents[0].id, entity_type="person", entity_value="unidentified_cctv_subject", entity_name="CCTV Subject")
        badge = Entity(incident_id=incidents[0].id, entity_type="badge", entity_value="7842", entity_name="Badge 7842")
        zone = Entity(incident_id=incidents[0].id, entity_type="location", entity_value="zone_b", entity_name="Restricted Zone B")
        db.session.add_all([person, badge, zone])
        db.session.flush()

        rel = EntityRelationship(entity_a_id=badge.id, entity_b_id=zone.id, relationship_type="accessed", confidence=0.95)
        db.session.add(rel)

        # Timeline events
        timeline_data = [
            (now - timedelta(hours=3, minutes=2), "Person detected on Camera 7", "Motion sensor triggered on camera covering approach to Zone B", "CCTV_DETECTION"),
            (now - timedelta(hours=3, minutes=1, seconds=57), "Person enters restricted zone", "CCTV confirms entry into Zone B restricted area", "CCTV_DETECTION"),
            (now - timedelta(hours=3, minutes=1, seconds=55), "Badge 7842 used", "Access control system logs badge scan at Zone B entrance", "ACCESS_ATTEMPT"),
            (now - timedelta(hours=3, minutes=1, seconds=49), "Door opens", "Zone B door unlocks and opens", "DOOR_OPEN"),
            (now - timedelta(hours=3, minutes=1, seconds=45), "Security alert triggered", "Automated alert sent to security team", "ALERT"),
        ]
        for i, (t, title, desc, etype) in enumerate(timeline_data):
            te = TimelineEvent(
                investigation_id=inv.id,
                event_time=t,
                title=title,
                description=desc,
                event_type=etype,
                source="system",
                severity="HIGH",
                sort_order=i,
            )
            db.session.add(te)

        # Findings
        findings_data = [
            {"title": "Unauthorized Access to Restricted Zone B", "description": "CCTV footage confirms an individual entered restricted Zone B at 22:41:03 without visible authorization.", "confidence": 0.88, "status": "CONFIRMED"},
            {"title": "Credential Sharing Suspected", "description": "Badge 7842 is registered to a different individual than the person detected on CCTV.", "confidence": 0.72, "status": "LIKELY"},
            {"title": "Pattern Match with Historical Incident", "description": "The access pattern mirrors a previous incident where badge 7842 was used by an unauthorized individual.", "confidence": 0.65, "status": "POSSIBLE"},
        ]
        findings = []
        for fd in findings_data:
            f = Finding(
                investigation_id=inv.id,
                title=fd["title"],
                description=fd["description"],
                confidence=fd["confidence"],
                status=fd["status"],
                evidence_refs=json.dumps([e.id for e in evidence_items]),
                reasoning="Based on multi-source evidence correlation",
            )
            db.session.add(f)
            db.session.flush()
            findings.append(f)

        # Risk score
        risk_factors = [
            {"factor": "Incident Severity", "impact": 40, "details": "HIGH"},
            {"factor": "Evidence Strength", "impact": 15, "details": "3 evidence items"},
            {"factor": "Event Count", "impact": 15, "details": "5 correlated events"},
            {"factor": "Entity Involvement", "impact": 9, "details": "3 entities"},
            {"factor": "Historical Pattern", "impact": 8, "details": "Similar incident found"},
        ]
        risk = RiskScore(
            investigation_id=inv.id,
            score=82,
            severity="CRITICAL",
            factors=json.dumps(risk_factors),
            explanation="Risk Score: 82/100 (CRITICAL). Restricted location + unauthorized access + strong CCTV evidence + badge correlation + historical pattern match.",
        )
        db.session.add(risk)

        # Report
        report = InvestigationReport(
            investigation_id=inv.id,
            title="Investigation Report - Unauthorized Access to Zone B",
            executive_summary="ARGUS autonomous investigation identified unauthorized access to restricted Zone B at 22:41. Multiple evidence sources (CCTV, access logs, historical records) were correlated to build a comprehensive picture of the incident.",
            incident_overview="An alert was triggered for unauthorized person detected in restricted area at 22:41. ARGUS initiated autonomous investigation, collecting and analyzing evidence from multiple sources.",
            timeline_section="22:40:58 - Camera detects person approaching; 22:41:03 - Person enters restricted zone; 22:41:05 - Badge 7842 used at door reader; 22:41:11 - Door opens; 22:41:15 - Security alert triggered",
            evidence_collected="Total evidence items: 3. Sources: CCTV video, access logs, camera snapshot. All evidence processed through vision pipeline and log analysis.",
            evidence_correlation="Temporal correlation within 2-second windows linked CCTV detection with badge usage. Entity correlation linked badge registration to employee records. Historical pattern matching identified similar incidents.",
            entities_involved="Person (unidentified CCTV subject), Badge 7842, Restricted Zone B, Access Control System",
            key_findings="1. Unauthorized access confirmed (CONFIRMED, 88% confidence)\n2. Credential sharing suspected (LIKELY, 72%)\n3. Historical pattern match (POSSIBLE, 65%)",
            risk_assessment="Risk Score: 82/100 (CRITICAL). Factors: restricted location, unauthorized access, strong evidence, badge correlation, historical recurrence.",
            confidence_level="HIGH (0.82)",
            recommended_actions="1. Review badge 7842 holder identity\n2. Check additional camera angles\n3. Interview relevant personnel\n4. Review access policy for Zone B\n5. Consider temporary access restriction",
            human_review_status="PENDING",
        )
        db.session.add(report)

        # Approval
        approval = Approval(
            finding_id=findings[0].id,
            investigation_id=inv.id,
            user_id=users["investigator"].id,
            decision="APPROVED",
            comments="Evidence is strong. CCTV and access logs clearly corroborate unauthorized access.",
        )
        db.session.add(approval)

        # Audit logs
        audit_data = [
            ("admin@example.com", "LOGIN", "user"),
            ("investigator@example.com", "LOGIN", "user"),
            ("investigator@example.com", "INCIDENT_CREATED", "incident"),
            ("investigator@example.com", "INVESTIGATION_STARTED", "investigation"),
            ("investigator@example.com", "EVIDENCE_UPLOADED", "evidence"),
            ("investigator@example.com", "INVESTIGATION_APPROVED", "investigation"),
        ]
        for email, action, rtype in audit_data:
            u = User.query.filter_by(email=email).first()
            if u:
                log = AuditLog(user_id=u.id, action=action, resource_type=rtype, ip_address="192.168.1.100", created_at=now - timedelta(hours=random.randint(1, 24)))
                db.session.add(log)

        # Notifications
        notif_data = [
            (users["investigator"].id, "Investigation Complete", "ARGUS completed investigation of Unauthorized Person in Restricted Zone B", "investigation_complete"),
            (users["investigator"].id, "Approval Required", "New findings await your review", "approval_required"),
            (users["admin"].id, "Critical Incident", "New CRITICAL incident: After-Hours Server Room Access", "critical_incident"),
        ]
        for uid, title, msg, ntype in notif_data:
            notif = Notification(user_id=uid, title=title, message=msg, notification_type=ntype)
            db.session.add(notif)

        # Tool executions
        tools = ["collect_video_evidence", "search_logs", "search_rag", "analyze_video", "detect_objects", "correlate_events", "calculate_risk"]
        for i, tool in enumerate(tools):
            te = ToolExecution(
                investigation_id=inv.id,
                tool_name=tool,
                status="COMPLETED",
                started_at=now - timedelta(hours=2, minutes=30 - i * 4),
                completed_at=now - timedelta(hours=2, minutes=29 - i * 4),
                duration_ms=random.randint(200, 2000),
            )
            db.session.add(te)

        # Second investigation (in progress for another incident)
        inv2 = Investigation(
            incident_id=incidents[1].id,
            status="RUNNING",
            progress=55,
            current_step="Events correlated",
            created_by=users["investigator"].id,
            started_at=now - timedelta(minutes=30),
        )
        db.session.add(inv2)

        # Additional evidence for other incidents
        ev2 = Evidence(
            incident_id=incidents[1].id,
            investigation_id=inv2.id,
            title="Server Room Access Log",
            source_type="LOG",
            evidence_type="log",
            filename="server_room_log.txt",
            processing_status="COMPLETED",
            confidence_score=0.90,
            uploaded_by=users["investigator"].id,
        )
        db.session.add(ev2)

        db.session.commit()
        print("✓ Database seeded successfully!")
        print("  Demo users:")
        print("    admin@example.com / password123")
        print("    investigator@example.com / password123")
        print("    analyst@example.com / password123")
        print("    viewer@example.com / password123")
        print(f"  Created {len(incidents)} incidents")
        print(f"  Created 2 investigations")
        print(f"  Created {len(evidence_items)} evidence items")


if __name__ == "__main__":
    seed()
