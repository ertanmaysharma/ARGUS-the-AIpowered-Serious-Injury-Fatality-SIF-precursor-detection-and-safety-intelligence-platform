from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity, get_jwt
from app.extensions import db
from app.models import User, Role
from app.utils.audit import log_audit
import re

auth_bp = Blueprint("auth", __name__)

PASSWORD_REGEX = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{8,}$")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No data provided"}}), 400

    email = data.get("email", "").strip()
    password = data.get("password", "")
    username = data.get("username", "").strip()

    if not email or not password or not username:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "Email, password, and username required"}}), 400

    if not PASSWORD_REGEX.match(password):
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "Password must be at least 8 characters with letters and numbers"}}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "error": {"code": "CONFLICT", "message": "Email already registered"}}), 409

    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "error": {"code": "CONFLICT", "message": "Username already taken"}}), 409

    role = Role.query.filter_by(name="ANALYST").first()
    if not role:
        role = Role.query.first()

    user = User(
        email=email,
        username=username,
        first_name=data.get("first_name", ""),
        last_name=data.get("last_name", ""),
        role_id=role.id,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    log_audit(user.id, "REGISTER", "user", user.id)

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify({
        "success": True,
        "data": {
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "error": {"code": "INVALID_REQUEST", "message": "No data provided"}}), 400

    email = data.get("email", "").strip()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        if user:
            log_audit(user.id, "LOGIN_FAILED", "user", user.id)
        return jsonify({"success": False, "error": {"code": "UNAUTHORIZED", "message": "Invalid credentials"}}), 401

    if not user.is_active:
        return jsonify({"success": False, "error": {"code": "UNAUTHORIZED", "message": "Account deactivated"}}), 401

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    log_audit(user.id, "LOGIN", "user", user.id)

    return jsonify({
        "success": True,
        "data": {
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }
    })


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    access_token = create_access_token(identity=user_id)
    return jsonify({"success": True, "data": {"access_token": access_token}})


@auth_bp.route("/logout", methods=["POST"])
@jwt_required(optional=True)
def logout():
    user_id = get_jwt_identity()
    if user_id:
        log_audit(int(user_id), "LOGOUT", "user", int(user_id))
    return jsonify({"success": True, "data": {"message": "Logged out successfully"}})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({"success": False, "error": {"code": "NOT_FOUND", "message": "User not found"}}), 404
    return jsonify({"success": True, "data": user.to_dict()})
