from __future__ import annotations

import csv
import math
from pathlib import Path


CITIES: list[str] = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Mumbai",
    "Pune",
    "Delhi",
    "Kolkata",
    "Jaipur",
    "Ahmedabad",
    "Bhopal",
]


# Approximate city centers (lat, lon).
CITY_COORDS: dict[str, tuple[float, float]] = {
    "Hyderabad": (17.3850, 78.4867),
    "Bangalore": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
    "Delhi": (28.6139, 77.2090),
    "Kolkata": (22.5726, 88.3639),
    "Jaipur": (26.9124, 75.7873),
    "Ahmedabad": (23.0225, 72.5714),
    "Bhopal": (23.2599, 77.4126),
}


def _haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = a
    lat2, lon2 = b
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    h = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * r * math.asin(math.sqrt(h))


def _road_distance_km(a_city: str, b_city: str) -> int:
    """
    Create "realistic" road distances by scaling crow-fly distance.
    A mild, stable factor approximates detours/road curvature.
    """
    d = _haversine_km(CITY_COORDS[a_city], CITY_COORDS[b_city])
    factor = 1.18
    return int(round(d * factor))


def _empty_matrix(n: int) -> list[list[int]]:
    return [[0 for _ in range(n)] for _ in range(n)]


def build_graph_adjacency() -> dict[str, dict[str, int]]:
    """
    Defines a connected road network (sparse) and assigns distances.
    Distances are symmetric and represent undirected roads.
    """
    edges: set[tuple[str, str]] = set()

    def add(a: str, b: str) -> None:
        if a == b:
            return
        x, y = (a, b) if a < b else (b, a)
        edges.add((x, y))

    # South / Deccan / West
    add("Hyderabad", "Bangalore")
    add("Hyderabad", "Chennai")
    add("Hyderabad", "Mumbai")
    add("Hyderabad", "Bhopal")
    add("Bangalore", "Chennai")
    add("Bangalore", "Pune")
    add("Chennai", "Kolkata")
    add("Mumbai", "Pune")
    add("Mumbai", "Ahmedabad")
    add("Pune", "Bhopal")

    # Central / North / West
    add("Bhopal", "Delhi")
    add("Bhopal", "Ahmedabad")
    add("Ahmedabad", "Jaipur")
    add("Jaipur", "Delhi")
    add("Delhi", "Kolkata")

    # Extra connectors for robustness
    add("Mumbai", "Delhi")
    add("Bangalore", "Hyderabad")  # already via set, harmless

    adj: dict[str, dict[str, int]] = {c: {} for c in CITIES}
    for a, b in edges:
        dist = _road_distance_km(a, b)
        adj[a][b] = dist
        adj[b][a] = dist
    return adj


def generate_graph_csv(target_path: str | Path) -> Path:
    """
    Create graph.csv as adjacency matrix:
    - first row: city count
    - second row: city names
    - remaining: N rows of N ints (0 = no direct road / diagonal)
    """
    target = Path(target_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    adj = build_graph_adjacency()
    n = len(CITIES)
    matrix = _empty_matrix(n)
    idx = {c: i for i, c in enumerate(CITIES)}
    for a, nbrs in adj.items():
        i = idx[a]
        for b, d in nbrs.items():
            j = idx[b]
            matrix[i][j] = d

    with target.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([n])
        w.writerow(CITIES)
        for row in matrix:
            w.writerow(row)
    return target


def ensure_graph_csv(target_path: str | Path) -> Path:
    target = Path(target_path)
    if not target.exists():
        return generate_graph_csv(target)
    return target

