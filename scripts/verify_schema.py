import requests
from pathlib import Path

token = (Path.home() / ".config/campusmeet/access_token").read_text().strip()
project = "knzfwvyrwuaulxkjelwo"

sql = """
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
AND table_name IN ('profiles', 'posts')
ORDER BY table_name;
"""

response = requests.post(
    f"https://api.supabase.com/v1/projects/{project}/database/query",
    headers={"Authorization": f"Bearer {token}"},
    json={"query": sql},
    timeout=60
)

print("HTTP:", response.status_code)
print(response.text)
