from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import User, Role
from app.auth.decorators import role_required

users_bp = Blueprint("users", __name__)


@users_bp.route("", methods=["GET"])
@jwt_required()
@role_required("ADMIN")
def list_users():
    users = User.query.all()
    return jsonify({"success": True, "data": [u.to_dict() for u in users]})


@users_bp.route("/<int:user_id>", methods=["GET"])
@jwt_required()
@role_required("ADMIN")
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({"success": True, "data": user.to_dict()})


@users_bp.route("/<int:user_id>", methods=["PUT"])
@jwt_required()
@role_required("ADMIN")
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No data"}}), 400

    if "first_name" in data:
        user.first_name = data["first_name"]
    if "last_name" in data:
        user.last_name = data["last_name"]
    if "is_active" in data:
        user.is_active = data["is_active"]
    if "role_id" in data:
        user.role_id = data["role_id"]

    db.session.commit()
    return jsonify({"success": True, "data": user.to_dict()})


@users_bp.route("/roles", methods=["GET"])
@jwt_required()
def list_roles():
    roles = Role.query.all()
    return jsonify({"success": True, "data": [r.to_dict() for r in roles]})
