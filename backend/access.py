from flask import session
from backend.students import get_my_profile


def require_active_student():
    token = session.get("access_token")

    if not token:
        return False, "Login required.", 401

    try:
        response = get_my_profile(token)

        if not response.ok:
            session.clear()
            return False, "Session expired or invalid.", 401

        profiles = response.json()

        if not profiles:
            session.clear()
            return False, "Student profile not found.", 403

        profile = profiles[0]

        if profile.get("role") != "student":
            return False, "Student access only.", 403

        if profile.get("is_suspended"):
            session.clear()
            return False, "This account is suspended.", 403

        return True, None, None

    except Exception:
        return False, "Unable to verify account status.", 503
