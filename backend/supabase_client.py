import requests
from config import SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY

class SupabaseClient:
    def __init__(self):
        self.url = SUPABASE_URL.rstrip("/")
        self.key = SUPABASE_PUBLISHABLE_KEY

    def request(self, endpoint, method="GET", token=None, data=None):
        headers = {
            "apikey": self.key,
            "Content-Type": "application/json"
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        response = requests.request(
            method,
            f"{self.url}/rest/v1/{endpoint}",
            headers=headers,
            json=data,
            timeout=20
        )

        return response

supabase = SupabaseClient()
