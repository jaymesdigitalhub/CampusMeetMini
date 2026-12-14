import requests
import re
from pathlib import Path

token_file = Path.home() / ".config/campusmeet/access_token"
token = token_file.read_text().strip()

if not token:
    raise SystemExit("Access token is missing.")

project_ref = input("Enter CampusMeetMini project reference: ").strip()

if not re.fullmatch(r"[a-z0-9]{20}", project_ref):
    raise SystemExit("Invalid project reference.")

sql_file = Path("database/schema.sql")

if not sql_file.exists():
    raise SystemExit("Database schema file not found.")

sql = sql_file.read_text()

url = f"https://api.supabase.com/v1/projects/{project_ref}/database/query"

print("\nConnecting to Supabase...")

try:
    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        json={"query": sql},
        timeout=90
    )

    if response.status_code == 201:
        print("\nSUCCESS: Database schema executed.")
        print(response.text)
    else:
        print(f"\nRequest failed: HTTP {response.status_code}")
        print(response.text)

except requests.RequestException as error:
    print(f"\nConnection error: {error}")
