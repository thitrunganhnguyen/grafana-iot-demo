import requests
from datetime import datetime, timedelta

# -------------------------
# InfluxDB
# -------------------------
ORG = "demo-org"
BUCKET = "demo-bucket"
TOKEN = "demo-token-123456789"
INFLUX_URL = f"http://localhost:8086/api/v2/write?org={ORG}&bucket={BUCKET}&precision=s"

# -------------------------
# Ort: Berlin
# -------------------------
LATITUDE = 52.52
LONGITUDE = 13.41
TIMEZONE = "Europe/Berlin"

# Zeitraum: letzte 7 Tage
end_date = datetime.now().date()
start_date = end_date - timedelta(days=30)

# -------------------------
# Open-Meteo: historische Temperatur
# -------------------------
weather_url = (
    "https://archive-api.open-meteo.com/v1/archive"
    f"?latitude={LATITUDE}"
    f"&longitude={LONGITUDE}"
    f"&start_date={start_date.isoformat()}"
    f"&end_date={end_date.isoformat()}"
    f"&hourly=temperature_2m"
    f"&timezone={TIMEZONE}"
)

response = requests.get(weather_url, timeout=30)
response.raise_for_status()
data = response.json()

times = data["hourly"]["time"]
temperatures = data["hourly"]["temperature_2m"]

headers = {
    "Authorization": f"Token {TOKEN}",
    "Content-Type": "text/plain; charset=utf-8",
}

count = 0

for t, temp in zip(times, temperatures):
    dt = datetime.fromisoformat(t)
    timestamp = int(dt.timestamp())

    line = f"weather_data,location=berlin temperature={temp:.2f} {timestamp}"

    r = requests.post(INFLUX_URL, headers=headers, data=line, timeout=15)

    print(r.status_code, line)
    if r.status_code < 300:
        count += 1
    else:
        print("Fehler:", r.text)

print(f"Fertig. {count} Temperaturdaten importiert.")