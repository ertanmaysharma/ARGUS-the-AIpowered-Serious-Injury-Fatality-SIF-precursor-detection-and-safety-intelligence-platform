from datetime import datetime, timezone
import bcrypt
from app.extensions import db


class Role(db.Model):
    __tablename__ = "roles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(255))
    users = db.relationship("User", backref="role", lazy="dynamic")

    def to_dict(self):
        return {"id": self.id, "name": self.name, "description": self.description}


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def set_password(self, password):
        self.password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def check_password(self, password):
        return bcrypt.checkpw(password.encode("utf-8"), self.password_hash.encode("utf-8"))

    def to_dict(self, include_role=True):
        data = {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
        if include_role and self.role:
            data["role"] = self.role.to_dict()
        return data


class Incident(db.Model):
    __tablename__ = "incidents"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    severity = db.Column(db.String(20), default="MEDIUM")  # LOW, MEDIUM, HIGH, CRITICAL
    status = db.Column(db.String(30), default="NEW")  # NEW, INVESTIGATING, AWAITING_REVIEW, APPROVED, REJECTED, RESOLVED, ARCHIVED
    location = db.Column(db.String(255))
    source = db.Column(db.String(100))
    tags = db.Column(db.Text, default="[]")  # JSON array
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    creator = db.relationship("User", foreign_keys=[created_by], backref="created_incidents")
    assignee = db.relationship("User", foreign_keys=[assigned_to], backref="assigned_incidents")
    investigations = db.relationship("Investigation", backref="incident", lazy="dynamic", cascade="all, delete-orphan")
    evidence_items = db.relationship("Evidence", backref="incident", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self, minimal=False):
        data = {
            "id": self.id,
            "title": self.title,
            "severity": self.severity,
            "status": self.status,
            "location": self.location,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if not minimal:
            data["description"] = self.description
            data["tags"] = self.tags
            data["created_by"] = self.created_by
            data["assigned_to"] = self.assigned_to
            if self.creator:
                data["creator_name"] = f"{self.creator.first_name or ''} {self.creator.last_name or ''}".strip() or self.creator.email
            if self.assignee:
                data["assignee_name"] = f"{self.assignee.first_name or ''} {self.assignee.last_name or ''}".strip() or self.assignee.email
        return data


class Investigation(db.Model):
    __tablename__ = "investigations"
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey("incidents.id"), nullable=False)
    status = db.Column(db.String(30), default="QUEUED")  # QUEUED, RUNNING, WAITING_FOR_EVIDENCE, COMPLETED, FAILED, CANCELLED
    current_step = db.Column(db.String(255))
    progress = db.Column(db.Integer, default=0)  # 0-100
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    error_message = db.Column(db.Text)
    reasoning_summary = db.Column(db.Text)

    investigator = db.relationship("User", backref="investigations")
    steps = db.relationship("InvestigationStep", backref="investigation", lazy="dynamic", cascade="all, delete-orphan")
    findings = db.relationship("Finding", backref="investigation", lazy="dynamic", cascade="all, delete-orphan")
    risk_score = db.relationship("RiskScore", backref="investigation", uselist=False, cascade="all, delete-orphan")
    report = db.relationship("InvestigationReport", backref="investigation", uselist=False, cascade="all, delete-orphan")
    tool_executions = db.relationship("ToolExecution", backref="investigation", lazy="dynamic", cascade="all, delete-orphan")
    timeline_events = db.relationship("TimelineEvent", backref="investigation", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "status": self.status,
            "current_step": self.current_step,
            "progress": self.progress,
            "created_by": self.created_by,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "error_message": self.error_message,
            "reasoning_summary": self.reasoning_summary,
        }


class Evidence(db.Model):
    __tablename__ = "evidence"
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey("incidents.id"), nullable=False)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"))
    title = db.Column(db.String(255))
    source_type = db.Column(db.String(50), default="UPLOAD")  # UPLOAD, LIVE_CAMERA, CCTV, LOG, DATABASE, DOCUMENT
    evidence_type = db.Column(db.String(50))  # video, image, text, pdf, csv, json, log
    filename = db.Column(db.String(500))
    file_path = db.Column(db.String(1000))
    file_size = db.Column(db.Integer)
    checksum = db.Column(db.String(64))
    mime_type = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime)
    location = db.Column(db.String(255))
    metadata_json = db.Column(db.Text, default="{}")  # JSON
    processing_status = db.Column(db.String(30), default="PENDING")  # PENDING, PROCESSING, COMPLETED, FAILED
    extracted_info = db.Column(db.Text, default="{}")  # JSON
    confidence_score = db.Column(db.Float)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    capture_start_time = db.Column(db.DateTime)
    capture_end_time = db.Column(db.DateTime)
    duration = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    uploader = db.relationship("User", backref="uploaded_evidence")
    detections = db.relationship("ObjectDetection", backref="evidence", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "investigation_id": self.investigation_id,
            "title": self.title,
            "source_type": self.source_type,
            "evidence_type": self.evidence_type,
            "filename": self.filename,
            "file_size": self.file_size,
            "checksum": self.checksum,
            "mime_type": self.mime_type,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "location": self.location,
            "processing_status": self.processing_status,
            "confidence_score": self.confidence_score,
            "uploaded_by": self.uploaded_by,
            "duration": self.duration,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class ObjectDetection(db.Model):
    __tablename__ = "object_detections"
    id = db.Column(db.Integer, primary_key=True)
    evidence_id = db.Column(db.Integer, db.ForeignKey("evidence.id"), nullable=False)
    object_class = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    frame_number = db.Column(db.Integer)
    frame_timestamp = db.Column(db.Float)
    bbox_x = db.Column(db.Float)
    bbox_y = db.Column(db.Float)
    bbox_width = db.Column(db.Float)
    bbox_height = db.Column(db.Float)
    metadata_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "evidence_id": self.evidence_id,
            "object_class": self.object_class,
            "confidence": self.confidence,
            "frame_number": self.frame_number,
            "frame_timestamp": self.frame_timestamp,
            "bbox": {"x": self.bbox_x, "y": self.bbox_y, "width": self.bbox_width, "height": self.bbox_height},
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey("incidents.id"), nullable=False)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"))
    event_type = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(255))
    description = db.Column(db.Text)
    timestamp = db.Column(db.DateTime)
    source = db.Column(db.String(100))
    source_id = db.Column(db.String(100))
    severity = db.Column(db.String(20))
    metadata_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "investigation_id": self.investigation_id,
            "event_type": self.event_type,
            "title": self.title,
            "description": self.description,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "source": self.source,
            "severity": self.severity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Entity(db.Model):
    __tablename__ = "entities"
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey("incidents.id"), nullable=False)
    entity_type = db.Column(db.String(50), nullable=False)  # person, badge, ip, device, location
    entity_value = db.Column(db.String(255), nullable=False)
    entity_name = db.Column(db.String(255))
    metadata_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "incident_id": self.incident_id,
            "entity_type": self.entity_type,
            "entity_value": self.entity_value,
            "entity_name": self.entity_name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EntityRelationship(db.Model):
    __tablename__ = "entity_relationships"
    id = db.Column(db.Integer, primary_key=True)
    entity_a_id = db.Column(db.Integer, db.ForeignKey("entities.id"), nullable=False)
    entity_b_id = db.Column(db.Integer, db.ForeignKey("entities.id"), nullable=False)
    relationship_type = db.Column(db.String(100), nullable=False)
    confidence = db.Column(db.Float)
    metadata_json = db.Column(db.Text, default="{}")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    entity_a = db.relationship("Entity", foreign_keys=[entity_a_id])
    entity_b = db.relationship("Entity", foreign_keys=[entity_b_id])

    def to_dict(self):
        return {
            "id": self.id,
            "entity_a_id": self.entity_a_id,
            "entity_b_id": self.entity_b_id,
            "relationship_type": self.relationship_type,
            "confidence": self.confidence,
        }


class TimelineEvent(db.Model):
    __tablename__ = "timeline_events"
    id = db.Column(db.Integer, primary_key=True)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False)
    event_time = db.Column(db.DateTime, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    event_type = db.Column(db.String(50))
    source = db.Column(db.String(100))
    source_id = db.Column(db.Integer)
    severity = db.Column(db.String(20))
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "investigation_id": self.investigation_id,
            "event_time": self.event_time.isoformat() if self.event_time else None,
            "title": self.title,
            "description": self.description,
            "event_type": self.event_type,
            "source": self.source,
            "severity": self.severity,
            "sort_order": self.sort_order,
        }


class Finding(db.Model):
    __tablename__ = "findings"
    id = db.Column(db.Integer, primary_key=True)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    confidence = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(30), default="CONFIRMED")  # CONFIRMED, LIKELY, POSSIBLE, INSUFFICIENT_EVIDENCE
    evidence_refs = db.Column(db.Text, default="[]")  # JSON array of evidence IDs
    reasoning = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    approvals = db.relationship("Approval", backref="finding", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "investigation_id": self.investigation_id,
            "title": self.title,
            "description": self.description,
            "confidence": self.confidence,
            "status": self.status,
            "evidence_refs": self.evidence_refs,
            "reasoning": self.reasoning,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class RiskScore(db.Model):
    __tablename__ = "risk_scores"
    id = db.Column(db.Integer, primary_key=True)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False, unique=True)
    score = db.Column(db.Integer, nullable=False)  # 0-100
    severity = db.Column(db.String(20), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    factors = db.Column(db.Text, default="[]")  # JSON array of risk factors
    explanation = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "investigation_id": self.investigation_id,
            "score": self.score,
            "severity": self.severity,
            "factors": self.factors,
            "explanation": self.explanation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class InvestigationStep(db.Model):
    __tablename__ = "investigation_steps"
    id = db.Column(db.Integer, primary_key=True)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False)
    step_name = db.Column(db.String(255), nullable=False)
    step_type = db.Column(db.String(100))
    status = db.Column(db.String(30), default="PENDING")  # PENDING, RUNNING, COMPLETED, FAILED, SKIPPED
    result_summary = db.Column(db.Text)
    tool_name = db.Column(db.String(100))
    input_data = db.Column(db.Text, default="{}")
    output_data = db.Column(db.Text, default="{}")
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "investigation_id": self.investigation_id,
            "step_name": self.step_name,
            "step_type": self.step_type,
            "status": self.status,
            "result_summary": self.result_summary,
            "tool_name": self.tool_name,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "sort_order": self.sort_order,
        }


class ToolExecution(db.Model):
    __tablename__ = "tool_executions"
    id = db.Column(db.Integer, primary_key=True)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False)
    tool_name = db.Column(db.String(100), nullable=False)
    input_params = db.Column(db.Text, default="{}")
    output_result = db.Column(db.Text, default="{}")
    status = db.Column(db.String(30), default="RUNNING")  # RUNNING, COMPLETED, FAILED
    started_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = db.Column(db.DateTime)
    duration_ms = db.Column(db.Integer)

    def to_dict(self):
        return {
            "id": self.id,
            "investigation_id": self.investigation_id,
            "tool_name": self.tool_name,
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "duration_ms": self.duration_ms,
        }


class InvestigationReport(db.Model):
    __tablename__ = "investigation_reports"
    id = db.Column(db.Integer, primary_key=True)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False, unique=True)
    title = db.Column(db.String(255))
    executive_summary = db.Column(db.Text)
    incident_overview = db.Column(db.Text)
    timeline_section = db.Column(db.Text)
    evidence_collected = db.Column(db.Text)
    evidence_correlation = db.Column(db.Text)
    entities_involved = db.Column(db.Text)
    key_findings = db.Column(db.Text)
    risk_assessment = db.Column(db.Text)
    confidence_level = db.Column(db.Text)
    recommended_actions = db.Column(db.Text)
    evidence_references = db.Column(db.Text, default="[]")
    human_review_status = db.Column(db.String(30), default="PENDING")  # PENDING, APPROVED, REJECTED
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "investigation_id": self.investigation_id,
            "title": self.title,
            "executive_summary": self.executive_summary,
            "incident_overview": self.incident_overview,
            "timeline_section": self.timeline_section,
            "evidence_collected": self.evidence_collected,
            "evidence_correlation": self.evidence_correlation,
            "entities_involved": self.entities_involved,
            "key_findings": self.key_findings,
            "risk_assessment": self.risk_assessment,
            "confidence_level": self.confidence_level,
            "recommended_actions": self.recommended_actions,
            "evidence_references": self.evidence_references,
            "human_review_status": self.human_review_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Approval(db.Model):
    __tablename__ = "approvals"
    id = db.Column(db.Integer, primary_key=True)
    finding_id = db.Column(db.Integer, db.ForeignKey("findings.id"), nullable=False)
    investigation_id = db.Column(db.Integer, db.ForeignKey("investigations.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    decision = db.Column(db.String(30), nullable=False)  # APPROVED, REJECTED, REQUEST_MORE_EVIDENCE
    comments = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", backref="approvals")

    def to_dict(self):
        return {
            "id": self.id,
            "finding_id": self.finding_id,
            "investigation_id": self.investigation_id,
            "user_id": self.user_id,
            "decision": self.decision,
            "comments": self.comments,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user_name": f"{self.user.first_name or ''} {self.user.last_name or ''}".strip() if self.user else None,
        }


class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    action = db.Column(db.String(100), nullable=False)
    resource_type = db.Column(db.String(50))
    resource_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", backref="audit_logs")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "details": self.details,
            "ip_address": self.ip_address,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user_email": self.user.email if self.user else None,
        }


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text)
    notification_type = db.Column(db.String(50))
    is_read = db.Column(db.Boolean, default=False)
    related_type = db.Column(db.String(50))
    related_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", backref="notifications")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "message": self.message,
            "notification_type": self.notification_type,
            "is_read": self.is_read,
            "related_type": self.related_type,
            "related_id": self.related_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Document(db.Model):
    __tablename__ = "documents"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255))
    content = db.Column(db.Text)
    doc_type = db.Column(db.String(50))  # policy, procedure, report, incident, notes
    source = db.Column(db.String(255))
    file_path = db.Column(db.String(1000))
    chunk_count = db.Column(db.Integer, default=0)
    indexed = db.Column(db.Boolean, default=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "doc_type": self.doc_type,
            "source": self.source,
            "chunk_count": self.chunk_count,
            "indexed": self.indexed,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EmbeddingMetadata(db.Model):
    __tablename__ = "embedding_metadata"
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id"))
    chunk_index = db.Column(db.Integer)
    chunk_text = db.Column(db.Text)
    metadata_json = db.Column(db.Text, default="{}")
    embedding_id = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class SystemConfiguration(db.Model):
    __tablename__ = "system_configurations"
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text)
    description = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {"id": self.id, "key": self.key, "value": self.value, "description": self.description}
