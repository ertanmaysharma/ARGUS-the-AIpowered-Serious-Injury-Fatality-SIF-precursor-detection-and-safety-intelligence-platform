from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Document
from app.auth.decorators import role_required

documents_bp = Blueprint("documents", __name__)


@documents_bp.route("", methods=["GET"])
@jwt_required()
def list_documents():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)
    query = Document.query.order_by(Document.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({"success": True, "data": {"documents": [d.to_dict() for d in pagination.items], "total": pagination.total}})


@documents_bp.route("", methods=["POST"])
@jwt_required()
@role_required("ADMIN", "INVESTIGATOR")
def create_document():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No data"}}), 400

    doc = Document(
        title=data.get("title", ""),
        content=data.get("content", ""),
        doc_type=data.get("doc_type", "notes"),
        source=data.get("source", ""),
        uploaded_by=user_id,
    )
    db.session.add(doc)
    db.session.commit()
    return jsonify({"success": True, "data": doc.to_dict()}), 201
