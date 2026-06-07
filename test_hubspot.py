import requests
from app.config import settings

url = "https://api.hubapi.com/crm/v3/objects/contacts"

headers = {
    "Authorization": f"Bearer {settings.HUBSPOT_ACCESS_TOKEN}",
    "Content-Type": "application/json",
}

response = requests.get(url, headers=headers)

print("STATUS:", response.status_code)
print("BODY:", response.json())
