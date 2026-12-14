import re
import requests
from pathlib import Path

token_file = Path.home() / ".config/campusmeet/access_token"
sql_file = Path("database/security_migration.sql")

if not token_file.exists():
    raise SystemExit("Access token file not found.")

token = token_file.read_text().strip()

if not token:
    raise SystemExit("Access token is empty.")

if not sql_file.exists():
    raise SystemExit("Migration SQL file not found.")

project_ref = input("Enter CampusMeetMini project reference: ").strip()

if not re.fullmatch(r"[a-z0-9]{20}", project_ref):
    raise SystemExit("Invalid project reference.")

url = (
    f"https://api.supabase.com/v1/projects/"
    f"{project_ref}/database/query"
)

try:
    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        json={"query": sql_file.read_text()},
        timeout=90
    )

    if response.status_code in (200, 201):
        print("SUCCESS: Security migration applied.")
    else:
        print(f"Migration failed: HTTP {response.status_code}")
        print(response.text)

except requests.RequestException as error:
    print(f"Connection error: {error}")
