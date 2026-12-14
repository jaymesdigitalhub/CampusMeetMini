import requests
from flask import session
from config import SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY

AUTH_URL = f"{SUPABASE_URL.rstrip('/')}/auth/v1"


def auth_request(endpoint, data):
    return requests.post(
        f"{AUTH_URL}/{endpoint}",
        headers={
            "apikey": SUPABASE_PUBLISHABLE_KEY,
            "Content-Type": "application/json"
        },
        json=data,
        timeout=20
    )


def register_student(email, password, full_name, matric_number, department):
    data = {
        "email": email,
        "password": password,
        "data": {
            "full_name": full_name,
            "matric_number": matric_number,
            "department": department
        }
    }
    return auth_request("signup", data)


def login_student(email, password):
    response = auth_request("token?grant_type=password", {
        "email": email,
        "password": password
    })

    if not response.ok:
        return response

    result = response.json()
    session["access_token"] = result["access_token"]
    session["refresh_token"] = result.get("refresh_token")
    session["user_id"] = result["user"]["id"]

    return response


def logout_student():
    token = session.get("access_token")

    if token:
        try:
            requests.post(
                f"{AUTH_URL}/logout",
                headers={
                    "apikey": SUPABASE_PUBLISHABLE_KEY,
                    "Authorization": f"Bearer {token}"
                },
                timeout=20
            )
        except requests.RequestException:
            pass

    session.clear()
