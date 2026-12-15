import json

import requests

URL = (
    "https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/"
    "prix-des-carburants-en-france-flux-instantane-v2/records"
)

response = requests.get(URL, params={"limit": 5}, timeout=30)
response.raise_for_status()
payload = response.json()

print("Nombre total de stations :", payload.get("total_count"))
print(json.dumps(payload["results"][0], indent=2, ensure_ascii=False))