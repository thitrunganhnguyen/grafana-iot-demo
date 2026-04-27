import requests

URL = "https://data.sensor.community/static/v1/data.json"

# ungefährer Bereich für Berlin
MIN_LAT, MAX_LAT = 52.33, 52.68
MIN_LON, MAX_LON = 13.09, 13.77

def to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

response = requests.get(URL, timeout=60)
response.raise_for_status()
data = response.json()

berlin_sensors = []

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
        value_type = v.get("value_type")
        value = v.get("value")
        values[value_type] = value

    p1 = to_float(values.get("P1"))   # meist PM10
    p2 = to_float(values.get("P2"))   # meist PM2.5
    temperature = to_float(values.get("temperature"))
    humidity = to_float(values.get("humidity"))
    pressure = to_float(values.get("pressure"))

    # nur Sensoren mit Luftqualitätsdaten behalten
    if p1 is None and p2 is None:
        continue

    berlin_sensors.append({
        "sensor_id": sensor.get("id"),
        "sensor_type": sensor.get("sensor_type", {}).get("name"),
        "lat": lat,
        "lon": lon,
        "P1_PM10": p1,
        "P2_PM25": p2,
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "timestamp": item.get("timestamp"),
    })

# sortieren: zuerst Sensoren mit möglichst vielen Werten
berlin_sensors.sort(
    key=lambda s: (
        s["P1_PM10"] is not None,
        s["P2_PM25"] is not None,
        s["temperature"] is not None,
        s["humidity"] is not None,
    ),
    reverse=True,
)

print(f"Gefundene Berliner Sensoren mit PM-Daten: {len(berlin_sensors)}\n")

for i, s in enumerate(berlin_sensors[:20], start=1):
    print(f"--- Sensor {i} ---")
    print(f"sensor_id     : {s['sensor_id']}")
    print(f"sensor_type   : {s['sensor_type']}")
    print(f"timestamp     : {s['timestamp']}")
    print(f"location      : {s['lat']}, {s['lon']}")
    print(f"PM10 (P1)     : {s['P1_PM10']}")
    print(f"PM2.5 (P2)    : {s['P2_PM25']}")
    print(f"temperature   : {s['temperature']}")
    print(f"humidity      : {s['humidity']}")
    print(f"pressure      : {s['pressure']}")
    print()