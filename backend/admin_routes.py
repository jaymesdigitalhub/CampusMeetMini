from flask import Blueprint, jsonify, request, session, render_template, abort

from backend.admin import (
    verify_admin,
    get_all_students,
    suspend_student
)

admin_bp = Blueprint("admin", __name__)


def admin_token():
    token = session.get("access_token")

    if not token:
        return None, (jsonify({"error": "Login required."}), 401)

    if not verify_admin(token):
        return None, (jsonify({"error": "Admin access denied."}), 403)

    return token, None


@admin_bp.route("/api/admin/students", methods=["GET"])
def students():
    token, error = admin_token()

    if error:
        return error

    result = get_all_students(token)

    if result is None:
        return jsonify({"error": "Unable to retrieve students."}), 500

    try:
        return jsonify(result.json()), result.status_code
    except ValueError:
        return jsonify({"error": "Invalid database response."}), 502


@admin_bp.route(
    "/api/admin/students/<student_id>/suspend",
    methods=["POST"]
)
def suspend(student_id):
    token, error = admin_token()

    if error:
        return error

    result = suspend_student(token, student_id)

    if result is None:
        return jsonify({"error": "Suspension request rejected."}), 400

    try:
        return jsonify(result.json()), result.status_code
    except ValueError:
        return jsonify({"error": "Invalid database response."}), 502


@admin_bp.route("/admin", methods=["GET"])
def admin_page():
    token = session.get("access_token")

    if not token or not verify_admin(token):
        abort(403)

    return render_template("admin.html")
