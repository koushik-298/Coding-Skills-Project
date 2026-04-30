# Smart Route Optimizer (Python Desktop App) — Project Report

## 1) Executive Summary
This project is a **Smart Route Optimization** desktop application written in **pure Python**. It loads a road network of **10 major Indian cities**, computes shortest routes using **Dijkstra’s Algorithm** (including **multi-stop routing**) and **Floyd–Warshall** (all-pairs shortest paths), and visualizes routes on a **real India map** using `tkintermapview`.

The app runs as a **Tkinter GUI** and can be launched with:

```bash
python main.py
```

---

## 2) Objectives
- Provide an easy UI to select a start city, destination, and optional intermediate stops.
- Compute:
  - **Shortest route for chosen stops** (multi-stop Dijkstra chaining).
  - **All-pairs shortest paths** (Floyd–Warshall) in a table view.
- Display results both as:
  - **Text output** (total distance + route path).
  - **Map visualization** (markers + polylines over India).

---

## 3) Constraints (As Required)
- **No web frameworks** (no Flask/Django).
- **No JavaScript/HTML** files.
- Desktop app only, **pure Python**.
- Only modules used:
  - built-in: `tkinter`, `csv`, `math`, `heapq`, `collections` (and standard library utilities)
  - pip: `tkintermapview`

---

## 4) Folder Structure

```
smart_route_project/
├── main.py              # Entry point
├── graph.py             # Graph data structure + algorithms
├── gui.py               # Tkinter GUI + map
├── data.py              # City coordinates + graph.csv generator
├── graph.csv            # Auto-generated city distance data
└── requirements.txt     # tkintermapview
```

---

## 5) Setup & Installation

### 5.1 Create environment (recommended)
```bash
python -m venv .venv
```

Activate (Windows PowerShell):
```bash
.venv\Scripts\Activate.ps1
```

### 5.2 Install dependency
```bash
pip install -r requirements.txt
```

### 5.3 Run the app
```bash
python main.py
```

If `tkintermapview` is missing, `main.py` shows a popup with the exact install command.

---

## 6) Dataset & CSV Design (`data.py` + `graph.csv`)

### 6.1 Cities included
- Hyderabad
- Bangalore
- Chennai
- Mumbai
- Pune
- Delhi
- Kolkata
- Jaipur
- Ahmedabad
- Bhopal

### 6.2 City coordinates (for map display)
`data.py` defines a `CITY_COORDS` dictionary:
- **Key**: city name
- **Value**: `(latitude, longitude)`

These coordinates are used by `gui.py` to place **pins** and draw **route lines**.

### 6.3 Road distance generation (realistic approximation)
To create realistic road distances:
- The code computes the **Haversine (great-circle)** distance between two cities (crow-fly distance).
- It multiplies by a mild factor (~1.18) to approximate real road detours and curvature.
- A sparse but connected set of edges defines “connected cities”.

### 6.4 `graph.csv` format (Adjacency Matrix)
`graph.csv` is generated automatically (if it does not exist) when you run `main.py`.

File format:
1. **Row 1**: number of cities \(N\)
2. **Row 2**: city names in order (comma-separated)
3. **Next N rows**: an \(N \times N\) adjacency matrix
   - `0` means **no direct road** between the two cities (or diagonal)
   - positive integer means **direct road distance in km**

Example structure:
```text
10
Hyderabad,Bangalore,...,Bhopal
0,590,608,733,...,782
590,0,342,0,...,0
...
```

---

## 7) Graph Model & Algorithms (`graph.py`)

### 7.1 Graph representation
After loading `graph.csv`, the graph is stored as:

```python
adj = {city: {neighbor: distance_km}}
```

This is an adjacency list using a **dict of dicts**.

### 7.2 Dijkstra’s Algorithm (Shortest path, single pair)
Implemented with:
- `heapq` as a **min-heap priority queue**
- `dist` dictionary for best-known distances
- `parent` dictionary to reconstruct the full route path

Output:
- **Shortest distance**
- **Full path** as a list of city names

### 7.3 Multi-stop routing (A → B → C → D)
Implemented by chaining Dijkstra across segments:
- Run Dijkstra for each consecutive pair:
  - \(A \rightarrow B\), then \(B \rightarrow C\), etc.
- Merge segment paths while removing duplicate join cities (so `B` doesn’t repeat).

Output:
- total distance across all segments
- merged full path

### 7.4 Floyd–Warshall (All pairs shortest paths)
Implemented with:
- `dist`: 2D list \(N \times N\) holding shortest distances
- `parent`: 2D list storing predecessor information to reconstruct paths

Outputs:
- `dist` matrix for every city pair
- a dictionary of reconstructed shortest paths between pairs

Complexity notes:
- Floyd–Warshall runs in **\(O(N^3)\)** time, which is fine for 10 cities.

---

## 8) GUI & Map Visualization (`gui.py`)

### 8.1 Layout
The UI is split into:
- **Left panel** (controls):
  - Stop dropdowns (city comboboxes)
  - “+ Add Stop”
  - “Find Shortest Route”
  - “Show All Pairs (Floyd-Warshall)”
  - “Demo: Bad Route vs Dijkstra”
  - Results label (distance + path)
- **Right panel** (map):
  - `TkinterMapView` centered on India:
    - latitude: `20.5`
    - longitude: `78.9`
    - zoom: `5`

### 8.2 Route drawing behavior
On route computation:
- Old markers/paths are cleared.
- **Red pin markers** are placed for cities on the route.
- A **polyline** is drawn connecting cities:
  - blue for “Find Shortest Route”
  - red + blue for “Demo”

### 8.3 Buttons behavior
- **Find Shortest Route**
  - Runs multi-stop Dijkstra for the selected stop list.
  - Draws blue route.
  - Shows distance + path text.

- **Show All Pairs (Floyd–Warshall)**
  - Computes all pairs shortest paths.
  - Opens a new window with a scrollable table of (From, To, Distance, Path).

- **Demo: Bad Route vs Dijkstra**
  - Treats your chosen stops as a “bad/forced route” (red).
  - Computes best start→end Dijkstra path (blue).
  - Displays both distances and both paths.

---

## 9) How to Use (Quick Guide)
1. Run `python main.py`
2. Select start and destination from the first two dropdowns.
3. Optional: click **“+ Add Stop”** to add more intermediate stops.
4. Click **“Find Shortest Route”** to compute and draw the route.
5. Click **“Show All Pairs (Floyd-Warshall)”** to see all shortest paths.
6. Click **“Demo: Bad Route vs Dijkstra”** to compare your chosen route vs optimal.

---

## 10) Troubleshooting

### 10.1 `ModuleNotFoundError: tkintermapview`
Install it:
```bash
pip install tkintermapview
```

### 10.2 Map not loading / blank tiles
Possible causes:
- No internet connection (map tiles require network access).
- Firewall/proxy restrictions.

### 10.3 `graph.csv` issues
- `graph.csv` is generated automatically on first run.
- If you manually edited it and the app fails to load, delete `graph.csv` and run again to regenerate.

---

## 11) Deliverables Checklist
- **Data**: 10 Indian cities, coordinates dict, realistic road distances, adjacency matrix `graph.csv`
- **Graph**: CSV loader, Dijkstra with heapq + full path, multi-stop chaining, Floyd–Warshall + all paths
- **GUI**: Tkinter layout, dynamic stops, map centered on India, markers + polylines, demo mode
- **Main**: entrypoint that generates `graph.csv` if missing and launches the GUI
- **Requirements**: `requirements.txt` includes only `tkintermapview`

