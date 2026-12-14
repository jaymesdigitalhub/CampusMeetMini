import uuid
import requests

from config import (
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY,
    SUPABASE_SECRET_KEY
)

BASE_URL = SUPABASE_URL.rstrip("/")


def privileged_headers():
    return {
        "apikey": SUPABASE_SECRET_KEY,
        "Content-Type": "application/json"
    }


def verify_admin(token):
    if not token:
        return None

    try:
        user_response = requests.get(
            f"{BASE_URL}/auth/v1/user",
            headers={
                "apikey": SUPABASE_PUBLISHABLE_KEY,
                "Authorization": f"Bearer {token}"
            },
            timeout=20
        )

        if not user_response.ok:
            return None

        user_id = user_response.json().get("id")

        if not user_id:
            return None

        admin_response = requests.get(
            f"{BASE_URL}/rest/v1/profiles",
            headers=privileged_headers(),
            params={
                "id": f"eq.{user_id}",
                "select": "id,role,is_suspended"
            },
            timeout=20
        )

        if not admin_response.ok:
            return None

        profiles = admin_response.json()

        if not profiles:
            return None

        profile = profiles[0]

        if profile["role"] != "admin":
            return None

        if profile["is_suspended"]:
            return None

        return user_id

    except (requests.RequestException, ValueError, KeyError):
        return None


def get_all_students(token):
    if not verify_admin(token):
        return None

    try:
        return requests.get(
            f"{BASE_URL}/rest/v1/profiles",
            headers=privileged_headers(),
            params={
                "select": "id,full_name,matric_number,department,role,is_suspended",
                "order": "created_at.desc"
            },
            timeout=20
        )
    except requests.RequestException:
        return None


def suspend_student(token, student_id):
    admin_id = verify_admin(token)

    if not admin_id:
        return None

    try:
        student_id = str(uuid.UUID(student_id))
    except (ValueError, TypeError, AttributeError):
        return None

    if student_id == admin_id:
        return None

    try:
        return requests.patch(
            f"{BASE_URL}/rest/v1/profiles",
            headers={
                **privileged_headers(),
                "Prefer": "return=representation"
            },
            params={
                "id": f"eq.{student_id}",
                "role": "eq.student"
            },
            json={"is_suspended": True},
            timeout=20
        )
    except requests.RequestException:
        return None
