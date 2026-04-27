import csv
import io
import requests
from datetime import date, timedelta

# -------------------------
# InfluxDB
# -------------------------
ORG = "demo-org"
BUCKET = "demo-bucket"
TOKEN = "demo-token-123456789"
INFLUX_URL = f"http://localhost:8086/api/v2/write?org={ORG}&bucket={BUCKET}&precision=s"

SENSOR_ID = 97097
SENSOR_TYPE = "sds011"   # aus deinem Ergebnis
DAYS = 90

headers = {
    "Authorization": f"Token {TOKEN}",
    "Content-Type": "text/plain; charset=utf-8",
}

def parse_timestamp(ts: str) -> int:
    # Beispiel: 2026-04-18T08:45:00
    from datetime import datetime
    return int(datetime.fromisoformat(ts).timestamp())

success = 0
skipped_days = 0

today = date.today()

for i in range(DAYS):
    day = today - timedelta(days=i)
    day_str = day.isoformat()

    csv_url = (
        f"https://archive.sensor.community/{day_str}/"
        f"{day_str}_{SENSOR_TYPE}_sensor_{SENSOR_ID}.csv"
    )

    try:
        r = requests.get(csv_url, timeout=30)
        if r.status_code != 200:
            print(f"Kein Archiv für {day_str}: {r.status_code}")
            skipped_days += 1
            continue

        content = r.text
        reader = csv.DictReader(io.StringIO(content), delimiter=";")

        for row in reader:
            ts_raw = row.get("timestamp") or row.get("Timestamp")
            if not ts_raw:
                continue

            fields = []

            # Häufige Spaltennamen im Archiv:
            # P1 = PM10, P2 = PM2.5
            p1 = row.get("P1")
            p2 = row.get("P2")

            if p1 not in (None, ""):
                try:
                    fields.append(f"pm10={float(p1)}")
                except ValueError:
                    pass

            if p2 not in (None, ""):
                try:
                    fields.append(f"pm25={float(p2)}")
                except ValueError:
                    pass

            if not fields:
                continue

            timestamp = parse_timestamp(ts_raw)

            line = (
                f"air_quality,city=berlin,sensor_id={SENSOR_ID} "
                + ",".join(fields)
                + f" {timestamp}"
            )

            wr = requests.post(INFLUX_URL, headers=headers, data=line, timeout=15)

            if wr.status_code < 300:
                success += 1
            else:
                print("Write-Fehler:", wr.status_code, wr.text)

        print(f"Importiert: {day_str}")

    except Exception as e:
        print(f"Fehler bei {day_str}: {e}")
        skipped_days += 1

print(f"Fertig. {success} Datenpunkte importiert. Übersprungene Tage: {skipped_days}")