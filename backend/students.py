import requests
from urllib.parse import quote

from backend.supabase_client import supabase
from config import SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY


def get_my_profile(token):
    return supabase.request(
        "profiles?select=id,full_name,matric_number,department,role,is_suspended",
        token=token
    )


def get_user_id(token):
    response = requests.get(
        f"{SUPABASE_URL.rstrip('/')}/auth/v1/user",
        headers={
            "apikey": SUPABASE_PUBLISHABLE_KEY,
            "Authorization": f"Bearer {token}"
        },
        timeout=20
    )
    response.raise_for_status()
    return response.json()["id"]


def update_profile(token, full_name, department):
    user_id = quote(get_user_id(token), safe="")

    return supabase.request(
        f"profiles?id=eq.{user_id}",
        method="PATCH",
        token=token,
        data={
            "full_name": full_name,
            "department": department
        }
    )


def get_student_directory(token):
    return supabase.request(
        "rpc/get_student_directory",
        method="POST",
        token=token,
        data={}
    )
