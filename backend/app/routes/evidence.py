import os
import hashlib
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import Evidence, Incident
from app.auth.decorators import role_required
from app.utils.audit import log_audit

evidence_bp = Blueprint("evidence", __name__)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in current_app.config.get("ALLOWED_EXTENSIONS", set())


def compute_checksum(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


@evidence_bp.route("/upload", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR", "ANALYST")
def upload_evidence():
    user_id = int(get_jwt_identity())
    incident_id = request.form.get("incident_id")
    investigation_id = request.form.get("investigation_id")
    source_type = request.form.get("source_type", "UPLOAD")
    title = request.form.get("title", "")

    if not incident_id:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "incident_id is required"}}), 400

    incident = Incident.query.get(int(incident_id))
    if not incident:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "Incident not found"}}), 404

    if "file" not in request.files:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No file provided"}}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No file selected"}}), 400

    if not allowed_file(file.filename):
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "File type not allowed"}}), 400

    filename = secure_filename(f"{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{file.filename}")
    upload_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], str(incident_id))
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)

    file_size = os.path.getsize(file_path)
    max_size = current_app.config.get("MAX_UPLOAD_SIZE", 100 * 1024 * 1024)
    if file_size > max_size:
        os.remove(file_path)
        return jsonify({"success": False, "error": {"code": "FILE_TOO_LARGE", "message": "File exceeds maximum size"}}), 413

    checksum = compute_checksum(file_path)
    ext = filename.rsplit(".", 1)[1].lower()

    evidence_type_map = {
        "mp4": "video", "avi": "video", "mov": "video", "mkv": "video", "webm": "video",
        "png": "image", "jpg": "image", "jpeg": "image", "gif": "image", "webp": "image",
        "pdf": "pdf", "csv": "csv", "json": "json", "txt": "text", "log": "log", "xml": "text",
    }

    evidence = Evidence(
        incident_id=int(incident_id),
        investigation_id=int(investigation_id) if investigation_id else None,
        title=title or file.filename,
        source_type=source_type,
        evidence_type=evidence_type_map.get(ext, "text"),
        filename=filename,
        file_path=file_path,
        file_size=file_size,
        checksum=checksum,
        mime_type=file.content_type,
        uploaded_by=user_id,
        processing_status="PENDING",
    )
    db.session.add(evidence)
    db.session.commit()

    log_audit(user_id, "EVIDENCE_UPLOADED", "evidence", evidence.id, f"File: {filename}")

    return jsonify({"success": True, "data": evidence.to_dict()}), 201


@evidence_bp.route("/<int:evidence_id>", methods=["GET"])
@jwt_required()
def get_evidence(evidence_id):
    evidence = Evidence.query.get_or_404(evidence_id)
    data = evidence.to_dict()
    detections = evidence.detections.all()
    data["detections"] = [d.to_dict() for d in detections]
    return jsonify({"success": True, "data": data})


@evidence_bp.route("", methods=["GET"])
@jwt_required()
def list_evidence():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    incident_id = request.args.get("incident_id", type=int)
    investigation_id = request.args.get("investigation_id", type=int)
    source_type = request.args.get("source_type")

    query = Evidence.query
    if incident_id:
        query = query.filter_by(incident_id=incident_id)
    if investigation_id:
        query = query.filter_by(investigation_id=investigation_id)
    if source_type:
        query = query.filter_by(source_type=source_type)

    query = query.order_by(Evidence.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "success": True,
        "data": {
            "evidence": [e.to_dict() for e in pagination.items],
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
        }
    })
