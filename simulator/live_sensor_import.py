import requests
from datetime import datetime
import time

# Influx
ORG = "demo-org"
BUCKET = "demo-bucket"
TOKEN = "demo-token-123456789"
INFLUX_URL = f"http://localhost:8086/api/v2/write?org={ORG}&bucket={BUCKET}&precision=s"

headers = {
    "Authorization": f"Token {TOKEN}",
    "Content-Type": "text/plain; charset=utf-8",
}

TARGET_SENSOR = 97097

while True:
    try:
        url = "https://data.sensor.community/static/v1/data.json"
        data = requests.get(url, timeout=30).json()

        for item in data:
            sensor_id = item.get("sensor", {}).get("id")
            if sensor_id != TARGET_SENSOR:
                continue

            values = {}
            for v in item.get("sensordatavalues", []):
                values[v["value_type"]] = v["value"]

            pm10 = values.get("P1")
            pm25 = values.get("P2")

            if pm10 is None or pm25 is None:
                continue

            timestamp = int(datetime.fromisoformat(item["timestamp"]).timestamp())

            line = f"air_quality,city=berlin,sensor_id=97097 pm10={float(pm10)},pm25={float(pm25)} {timestamp}"

            r = requests.post(INFLUX_URL, headers=headers, data=line)

            print("LIVE:", r.status_code, line)

        print("---- sleep 60 sec ----")
        time.sleep(60)

    except Exception as e:
        print("Error:", e)
        time.sleep(300)