from flask import Flask, jsonify, request, session, render_template
from flask_session import Session
from pathlib import Path
from flask_wtf.csrf import CSRFProtect, generate_csrf
from datetime import timedelta
import os
from config import FLASK_SECRET_KEY
from backend.auth import register_student, login_student, logout_student
from backend.students import get_my_profile, update_profile, get_student_directory
from backend.posts import get_posts, create_post, delete_post
from backend.access import require_active_student
from backend.admin_routes import admin_bp

app = Flask(__name__)
session_dir = Path(app.instance_path) / "sessions"
session_dir.mkdir(parents=True, exist_ok=True)
os.chmod(app.instance_path, 0o700)
os.chmod(session_dir, 0o700)

app.config.update(
    SECRET_KEY=FLASK_SECRET_KEY,
    SESSION_TYPE="filesystem",
    SESSION_FILE_DIR=str(session_dir),
    SESSION_PERMANENT=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("FLASK_ENV") == "production",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2)
)

Session(app)
csrf = CSRFProtect(app)
app.register_blueprint(admin_bp)

@app.route("/api/csrf", methods=["GET"])
def csrf_token():
    return jsonify({"csrf_token": generate_csrf()})

def response_data(result):
    try:
        data = result.json()
    except ValueError:
        data = {}

    return jsonify(data), result.status_code

def current_token():
    return session.get("access_token")


def active_student_error():
    active, message, status = require_active_student()
    if not active:
        return jsonify({"error": message}), status
    return None



@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({"status": "healthy"})

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid registration data."}), 400

    fields = ["email", "password", "full_name", "matric_number", "department"]
    if any(not isinstance(data.get(field), str) for field in fields):
        return jsonify({"error": "All fields must contain text."}), 400

    email = data["email"].strip()
    password = data["password"]
    full_name = data["full_name"].strip()
    matric_number = data["matric_number"].strip()
    department = data["department"].strip()

    if not all([email, password, full_name, matric_number, department]):
        return jsonify({"error": "All fields are required."}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters."}), 400

    if len(full_name) > 100 or len(department) > 100:
        return jsonify({"error": "Name and department must not exceed 100 characters."}), 400

    if len(matric_number) > 50:
        return jsonify({"error": "Matriculation number must not exceed 50 characters."}), 400

    if len(email) > 254 or "@" not in email or email.startswith("@") or email.endswith("@"):
        return jsonify({"error": "Enter a valid email address."}), 400

    try:
        result = register_student(
            email, password, full_name, matric_number, department
        )
        return response_data(result)
    except Exception:
        return jsonify({"error": "Registration could not be completed."}), 500

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    try:
        session.clear()
        result = login_student(email, password)

        if not result.ok:
            return response_data(result)

        profile = get_my_profile(current_token())

        if not profile.ok or not profile.json():
            session.clear()
            return jsonify({"error": "Unable to verify student profile."}), 403

        if profile.json()[0].get("is_suspended"):
            session.clear()
            return jsonify({"error": "This account is suspended."}), 403

        session.permanent = True
        return jsonify({"message": "Login successful."})
    except Exception:
        session.clear()
        return jsonify({"error": "Login could not be completed."}), 500

@app.route("/api/logout", methods=["POST"])
def logout():
    logout_student()
    return jsonify({"message": "Logged out successfully."})

@app.route("/api/profile", methods=["GET", "PATCH"])
def profile():
    token = current_token()
    if not token:
        return jsonify({"error": "Login required."}), 401

    access_error = active_student_error()
    if access_error:
        return access_error

    if request.method == "GET":
        return response_data(get_my_profile(token))

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid profile data."}), 400

    full_name = data.get("full_name")
    department = data.get("department")

    if not isinstance(full_name, str) or not isinstance(department, str):
        return jsonify({"error": "Name and department must be text."}), 400

    full_name = full_name.strip()
    department = department.strip()

    if not full_name or not department:
        return jsonify({"error": "Name and department are required."}), 400

    if len(full_name) > 100 or len(department) > 100:
        return jsonify({"error": "Name and department must not exceed 100 characters."}), 400

    return response_data(update_profile(token, full_name, department))

@app.route("/api/directory", methods=["GET"])
def directory():
    token = current_token()
    if not token:
        return jsonify({"error": "Login required."}), 401

    access_error = active_student_error()
    if access_error:
        return access_error

    result = get_student_directory(token)
    if not result.ok:
        return response_data(result)

    students = result.json()
    search = request.args.get("search", "").strip().lower()
    department = request.args.get("department", "").strip().lower()

    if search:
        students = [
            s for s in students
            if search in s["full_name"].lower()
        ]

    if department:
        students = [
            s for s in students
            if department in s["department"].lower()
        ]

    return jsonify(students)

@app.route("/api/posts", methods=["GET", "POST"])
def posts():
    token = current_token()
    if not token:
        return jsonify({"error": "Login required."}), 401

    access_error = active_student_error()
    if access_error:
        return access_error

    if request.method == "GET":
        return response_data(get_posts(token))

    data = request.get_json(silent=True) or {}
    content = str(data.get("content", "")).strip()

    if not content or len(content) > 2000:
        return jsonify({"error": "Post must contain 1–2000 characters."}), 400

    student_id = session.get("user_id")

    try:
        result = create_post(token, student_id, content)
        return response_data(result)
    except Exception:
        return jsonify({"error": "Post could not be created."}), 500

@app.route("/api/posts/<post_id>", methods=["DELETE"])
def remove_post(post_id):
    token = current_token()
    if not token:
        return jsonify({"error": "Login required."}), 401

    access_error = active_student_error()
    if access_error:
        return access_error

    return response_data(delete_post(token, post_id))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
