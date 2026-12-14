import os
import json
import secrets
import requests
from pathlib import Path

REF = "knzfwvyrwuaulxkjelwo"
TOKEN_FILE = Path.home() / ".config/campusmeet/access_token"
ENV_FILE = Path(".env")

if not TOKEN_FILE.exists():
    raise SystemExit("Personal Access Token file not found.")

token = TOKEN_FILE.read_text().strip()

response = requests.get(
    f"https://api.supabase.com/v1/projects/{REF}/api-keys",
    headers={"Authorization": f"Bearer {token}"},
    params={"reveal": "true"},
    timeout=30
)

if response.status_code != 200:
    raise SystemExit(
        f"Could not retrieve keys. HTTP {response.status_code}. "
        "Your token may need API Keys and API Key Secrets read permissions."
    )

keys = response.json()
publishable = next(
    (k["api_key"] for k in keys if k.get("type") == "publishable"), None
)
secret = next(
    (k["api_key"] for k in keys if k.get("type") == "secret"), None
)

if not publishable or not secret:
    raise SystemExit("Publishable or secret key was not found.")

existing = {}
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            existing[k] = v

existing.update({
    "SUPABASE_URL": f"https://{REF}.supabase.co",
    "SUPABASE_PUBLISHABLE_KEY": publishable,
    "SUPABASE_SECRET_KEY": secret,
    "FLASK_SECRET_KEY": existing.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
})

ENV_FILE.write_text(
    "".join(f"{k}={v}\n" for k, v in existing.items())
)
os.chmod(ENV_FILE, 0o600)

print("Supabase keys retrieved and saved securely to .env.")
print("Secret values were not displayed.")
