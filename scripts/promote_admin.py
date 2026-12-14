import requests
from pathlib import Path

token = (Path.home() / ".config/campusmeet/access_token").read_text().strip()

sql = """
UPDATE public.profiles
SET role = 'admin'
WHERE matric_number = 'ADMIN001'
AND role = 'student'
AND is_suspended = false
RETURNING full_name, matric_number, role;
"""

url = "https://api.supabase.com/v1/projects/knzfwvyrwuaulxkjelwo/database/query"

try:
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {token}"},
        json={"query": sql},
        timeout=90
    )
    print("HTTP:", response.status_code)
    print(response.text)
except requests.RequestException as error:
    print("Connection error:", error)
