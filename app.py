from flask import Flask, render_template_string, request
from collections import deque

app = Flask(__name__)

# Graf berbobot
graph = {
    "Batu 10": {"RSUP": 2, "Batu 8": 3},
    "RSUP": {"Batu 10": 2, "Kampung Bugis": 4},
    "Batu 8": {"Batu 10": 3, "Kota Piring": 2},
    "Kampung Bugis": {"RSUP": 4, "Senggarang": 3},
    "Kota Piring": {"Batu 8": 2, "Senggarang": 5},
    "Senggarang": {"Kampung Bugis": 3, "Kota Piring": 5}
}

# Koordinat titik di Tanjungpinang
coords = {
    "Batu 10": [0.9200411, 104.5120340],
    "RSUP": [0.9241577, 104.5000892],
    "Batu 8": [0.90031, 104.48648],
    "Kampung Bugis": [0.9551846, 104.4707004],
    "Kota Piring": [0.9173611, 104.4852806],
    "Senggarang": [0.9614345, 104.4310834],
}

map_center = [0.91683, 104.44329]

def path_cost(path):
    total = 0
    for a, b in zip(path, path[1:]):
        total += graph[a][b]
    return total

def bfs(start, goal):
    if start == goal:
        return [start], 0

    queue = deque([[start]])
    visited = {start}

    while queue:
        path = queue.popleft()
        node = path[-1]

        if node == goal:
            return path, path_cost(path)

        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])

    return None, None

def dfs(start, goal):
    if start == goal:
        return [start], 0

    stack = [[start]]
    visited = set()

    while stack:
        path = stack.pop()
        node = path[-1]

        if node == goal:
            return path, path_cost(path)

        if node in visited:
            continue
        visited.add(node)

        neighbors = list(graph[node].keys())[::-1]
        for neighbor in neighbors:
            if neighbor not in visited:
                stack.append(path + [neighbor])

    return None, None

def route_coords(path):
    if not path:
        return []
    return [coords[node] for node in path]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>BFS dan DFS - Peta Tanjungpinang</title>

    <link
        rel="stylesheet"
        href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
        crossorigin=""
    />

    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #1a1a59;
        }

        .container {
            width: min(1100px, 92%);
            margin: 30px auto;
            background: white;
            padding: 24px;
            border-radius: 16px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
        }

        h1 {
            text-align: center;
            margin-top: 0;
            margin-bottom: 22px;
        }

        .form {
            display: grid;
            gap: 14px;
            margin-bottom: 18px;
        }

        .field label {
            display: block;
            margin-bottom: 6px;
            font-weight: bold;
        }

        select {
            width: 100%;
            padding: 10px 12px;
            border-radius: 10px;
            border: 1px solid #ccc;
            font-size: 15px;
        }

        .buttons {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 10px;
        }

        button {
            padding: 10px 12px;
            border-radius: 10px;
            border: none;
            background: #2563eb;
            color: white;
            font-size: 15px;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        .results {
            display: grid;
            gap: 12px;
            margin-bottom: 18px;
        }

        .result-card {
            padding: 16px;
            border-radius: 12px;
            background: #f8fafc;
            border: 1px solid #e5e7eb;
        }

        .result-card h2 {
            margin-top: 0;
        }

        .result-card.blue {
            border-left: 6px solid #2563eb;
        }

        .result-card.red {
            border-left: 6px solid #dc2626;
        }

        #map {
            height: 540px;
            width: 100%;
            border-radius: 14px;
            border: 1px solid #ddd;
            overflow: hidden;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Implementasi BFS dan DFS pada Peta Tanjungpinang</h1>

        <form method="POST" class="form">
            <div class="field">
                <label>Lokasi Awal</label>
                <select name="start" required>
                    <option value="">-- pilih lokasi awal --</option>
                    {% for node in nodes %}
                        <option value="{{ node }}" {% if start == node %}selected{% endif %}>{{ node }}</option>
                    {% endfor %}
                </select>
            </div>

            <div class="field">
                <label>Lokasi Tujuan</label>
                <select name="goal" required>
                    <option value="">-- pilih lokasi tujuan --</option>
                    {% for node in nodes %}
                        <option value="{{ node }}" {% if goal == node %}selected{% endif %}>{{ node }}</option>
                    {% endfor %}
                </select>
            </div>

            <div class="buttons">
                <button type="submit" name="method" value="bfs">Proses BFS</button>
                <button type="submit" name="method" value="dfs">Proses DFS</button>
                <button type="submit" name="method" value="compare">Bandingkan Keduanya</button>
            </div>
        </form>

        <div class="results">
            {% if result_bfs %}
            <div class="result-card blue">
                <h2>Hasil BFS</h2>
                <p><strong>Rute:</strong> {{ result_bfs.path | join(" → ") }}</p>
                <p><strong>Total Bobot:</strong> {{ result_bfs.cost }} km</p>
            </div>
            {% endif %}

            {% if result_dfs %}
            <div class="result-card red">
                <h2>Hasil DFS</h2>
                <p><strong>Rute:</strong> {{ result_dfs.path | join(" → ") }}</p>
                <p><strong>Total Bobot:</strong> {{ result_dfs.cost }} km</p>
            </div>
            {% endif %}
        </div>

        <div id="map"></div>
    </div>

    <script
        src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
        crossorigin=""
    ></script>

    <div
        id="route-data"
        data-map-center='{{ map_center | tojson }}'
        data-coords='{{ coords | tojson }}'
        data-bfs='{{ bfs_coords | tojson }}'
        data-dfs='{{ dfs_coords | tojson }}'
    ></div>

    <script>
        const routeDataElement = document.getElementById("route-data");

        const mapCenter = JSON.parse(routeDataElement.dataset.mapCenter);
        const coordsData = JSON.parse(routeDataElement.dataset.coords);
        const bfsRoute = JSON.parse(routeDataElement.dataset.bfs);
        const dfsRoute = JSON.parse(routeDataElement.dataset.dfs);

        const map = L.map("map").setView(mapCenter, 13);

        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
            maxZoom: 19,
            attribution: "© OpenStreetMap contributors"
        }).addTo(map);

        const markerPoints = [];
        Object.entries(coordsData).forEach(([name, coord]) => {
            markerPoints.push(coord);
            L.marker(coord).addTo(map).bindPopup(name);
        });

        let bounds = L.latLngBounds(markerPoints);

        if (bfsRoute.length > 1) {
            const bfsLine = L.polyline(bfsRoute, {
                color: "blue",
                weight: 5,
                opacity: 0.9
            }).addTo(map);
            bounds = bounds.extend(bfsLine.getBounds());
        }

        if (dfsRoute.length > 1) {
            const dfsLine = L.polyline(dfsRoute, {
                color: "red",
                weight: 5,
                dashArray: "8 8",
                opacity: 0.9
            }).addTo(map);
            bounds = bounds.extend(dfsLine.getBounds());
        }

        map.fitBounds(bounds, { padding: [20, 20] });
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    nodes = list(graph.keys())

    start = ""
    goal = ""
    method = "compare"

    result_bfs = None
    result_dfs = None
    bfs_coords = []
    dfs_coords = []

    if request.method == "POST":
        start = request.form.get("start", "")
        goal = request.form.get("goal", "")
        method = request.form.get("method", "compare")

        if start in graph and goal in graph:
            if method in ["bfs", "compare"]:
                path, cost = bfs(start, goal)
                if path:
                    bfs_coords = route_coords(path)
                    result_bfs = {"path": path, "cost": cost}

            if method in ["dfs", "compare"]:
                path, cost = dfs(start, goal)
                if path:
                    dfs_coords = route_coords(path)
                    result_dfs = {"path": path, "cost": cost}

    return render_template_string(
        HTML_TEMPLATE,
        nodes=nodes,
        start=start,
        goal=goal,
        result_bfs=result_bfs,
        result_dfs=result_dfs,
        coords=coords,
        map_center=map_center,
        bfs_coords=bfs_coords,
        dfs_coords=dfs_coords
    )

if __name__ == "__main__":
    app.run(debug=True)