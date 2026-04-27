import requests
from datetime import date
from collections import OrderedDict

LIVE_URL = "https://data.sensor.community/static/v1/data.json"

# ungefährer Bereich Berlin
MIN_LAT, MAX_LAT = 52.33, 52.68
MIN_LON, MAX_LON = 13.09, 13.77

# typische Archivtypen für Temperatur/Feuchte
ARCHIVE_TYPES = [
    "bme280",
    "bmp280",
    "htu21d",
    "sht3x",
    "sht31",
    "sht35",
    "dht22",
]

def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

def get_archive_url(day_str, sensor_type, sensor_id):
    return f"https://archive.sensor.community/{day_str}/{day_str}_{sensor_type}_sensor_{sensor_id}.csv"

response = requests.get(LIVE_URL, timeout=60)
response.raise_for_status()
data = response.json()

# doppelte sensor_id vermeiden
candidates = OrderedDict()

for item in data:
    location = item.get("location", {})
    sensor = item.get("sensor", {})

    lat = to_float(location.get("latitude"))
    lon = to_float(location.get("longitude"))

    if lat is None or lon is None:
        continue

    if not (MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON):
        continue

    values = {}
    for v in item.get("sensordatavalues", []):
        values[v.get("value_type")] = v.get("value")

    temperature = to_float(values.get("temperature"))
    humidity = to_float(values.get("humidity"))
    pressure = to_float(values.get("pressure"))

    # nur TH-Sensoren
    if temperature is None or humidity is None:
        continue

    sensor_id = sensor.get("id")
    if sensor_id is None:
        continue

    if sensor_id not in candidates:
        candidates[sensor_id] = {
            "sensor_id": sensor_id,
            "sensor_type_live": sensor.get("sensor_type", {}).get("name"),
            "lat": lat,
            "lon": lon,
            "temperature": temperature,
            "humidity": humidity,
            "pressure": pressure,
            "timestamp": item.get("timestamp"),
        }

today = date.today().isoformat()

print(f"Gefundene Berliner Kandidaten mit Temperatur + Feuchte: {len(candidates)}\n")

working = []

for c in list(candidates.values())[:80]:  # reicht erstmal
    sensor_id = c["sensor_id"]

    for archive_type in ARCHIVE_TYPES:
        url = get_archive_url(today, archive_type, sensor_id)

        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200 and "timestamp" in r.text.lower():
                c["archive_type"] = archive_type
                c["archive_url"] = url
                working.append(c)
                print("FUNKTIONIERT:")
                print(f"  sensor_id      : {sensor_id}")
                print(f"  live_type      : {c['sensor_type_live']}")
                print(f"  archive_type   : {archive_type}")
                print(f"  timestamp      : {c['timestamp']}")
                print(f"  location       : {c['lat']}, {c['lon']}")
                print(f"  temperature    : {c['temperature']}")
                print(f"  humidity       : {c['humidity']}")
                print(f"  pressure       : {c['pressure']}")
                print(f"  archive_url    : {url}")
                print()
                break
        except requests.RequestException:
            pass

if not working:
    print("Kein funktionierender Berliner Temperatur/Feuchte-Archivsensor gefunden.")
else:
    print(f"Insgesamt funktionierende Berliner TH-Archivsensoren: {len(working)}")