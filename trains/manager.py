from flask import Flask, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
from vvspy import get_departures

app = Flask(__name__)
CORS(app)  # Ensures the webpage is allowed to ask for data

# Your specific Station/Platform IDs
STATIONS = [
    {"id": 'de:08111:6008:1:1', "name": "Universität (Gleis 1)"},
    {"id": 'de:08111:6008:2:2', "name": "Universität (Gleis 2)"},
    {"id": 'de:08111:6008:3:3', "name": "Universität (Rtg Schranne)"},
    {"id": 'de:08111:6008:4:4', "name": "Universität (Rtg Forsthaus)"}
]
N_DEPARTURES = 5


@app.route('/')
def home():
    return send_file('index.html')


@app.route('/api/departures')
def api_departures():
    result_data = []
    fetch_timestamp = datetime.now().strftime('%H:%M:%S')

    for station in STATIONS:
        station_info = {"name": station["name"], "departures": []}
        try:
            departures = get_departures(station["id"], limit=N_DEPARTURES)

            # SAFETY CHECK: Only loop if departures were actually found
            if departures:
                for dep in departures:
                    station_info["departures"].append({
                        "line": getattr(dep.serving_line, 'symbol', getattr(dep.serving_line, 'number', '???')),
                        "direction": getattr(dep.serving_line, 'direction', 'Unknown'),
                        "planned": dep.datetime.strftime('%H:%M') if dep.datetime else "??:??",
                        "actual": dep.real_datetime.strftime('%H:%M') if dep.real_datetime else (
                            dep.datetime.strftime('%H:%M') if dep.datetime else "??:??"),
                        "delay": dep.delay if hasattr(dep, 'delay') and dep.delay else 0,
                        "cancelled": getattr(dep, 'cancelled', False)
                    })
        except Exception as e:
            print(f"Error fetching {station['name']}: {e}")

        result_data.append(station_info)

    return jsonify({
        "fetch_time": fetch_timestamp,
        "stations": result_data
    })


if __name__ == '__main__':
    print("🚀 Starting VVS API Server...")
    app.run(port=5000, debug=True)