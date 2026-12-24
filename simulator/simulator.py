import random
import time
import requests

API_URL = "http://127.0.0.1:8000"

# Login first to get token.
login_data = {
    "username": "murli@example.com",
    "password": "test1234",
}
response = requests.post(f"{API_URL}/login", data=login_data)
token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Possible alert types from a mobile network.
alert_types = [
    ("High packet loss", "Users reporting slow data speed", "high"),
    ("Link down", "Site connection lost", "critical"),
    ("High latency", "Ping is above normal level", "medium"),
    ("Cell overload", "Too many users on one cell", "high"),
    ("Low signal strength", "Coverage is weak in this area", "low"),
    ("Hardware alarm", "Fan failure in radio unit", "critical"),
]

print("Simulator started. Press Ctrl+C to stop.")

while True:
    title, description, severity = random.choice(alert_types)

    alert = {
        "title": title,
        "description": description,
        "severity": severity,
        "site_id": 1,
    }

    result = requests.post(f"{API_URL}/alerts", json=alert, headers=headers)
    print("Created alert:", title, "-", result.status_code)

    # Wait 5 seconds before next alert.
    time.sleep(5)