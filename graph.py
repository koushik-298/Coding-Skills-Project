from __future__ import annotations

import csv
import math
import heapq
from pathlib import Path


class Graph:
    def __init__(self) -> None:
        self.cities: list[str] = []
        self.adj: dict[str, dict[str, int]] = {}

    @classmethod
    def load_from_csv(cls, csv_path: str | Path) -> "Graph":
        p = Path(csv_path)
        with p.open("r", newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))

        if len(rows) < 3:
            raise ValueError("graph.csv is missing required rows.")

        n = int(rows[0][0])
        cities = [c.strip() for c in rows[1] if c.strip()]
        if len(cities) != n:
            raise ValueError("City count does not match header row.")

        matrix_rows = rows[2 : 2 + n]
        if len(matrix_rows) != n:
            raise ValueError("Adjacency matrix is incomplete.")

        g = cls()
        g.cities = cities
        g.adj = {c: {} for c in cities}

        for i, row in enumerate(matrix_rows):
            if len(row) != n:
                raise ValueError("Adjacency matrix row length mismatch.")
            for j, cell in enumerate(row):
                d = int(cell)
                if d > 0 and i != j:
                    a = cities[i]
                    b = cities[j]
                    g.adj[a][b] = d
        return g

    def dijkstra(self, start: str, end: str) -> tuple[float, list[str]]:
        if start not in self.adj or end not in self.adj:
            return math.inf, []
        if start == end:
            return 0.0, [start]

        dist: dict[str, float] = {c: math.inf for c in self.adj}
        parent: dict[str, str | None] = {c: None for c in self.adj}
        dist[start] = 0.0

        heap: list[tuple[float, str]] = [(0.0, start)]
        visited: set[str] = set()

        while heap:
            d_u, u = heapq.heappop(heap)
            if u in visited:
                continue
            visited.add(u)
            if u == end:
                break
            for v, w in self.adj[u].items():
                if v in visited:
                    continue
                alt = d_u + float(w)
                if alt < dist[v]:
                    dist[v] = alt
                    parent[v] = u
                    heapq.heappush(heap, (alt, v))

        if dist[end] == math.inf:
            return math.inf, []

        # Reconstruct path using parent[].
        path: list[str] = []
        cur: str | None = end
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        path.reverse()
        return dist[end], path

    def dijkstra_multi_stop(self, stops: list[str]) -> tuple[float, list[str]]:
        """
        Chain Dijkstra across [A -> B -> C -> ...].
        Removes duplicate intermediate cities at segment joins.
        """
        if len(stops) < 2:
            return 0.0, stops[:]

        total = 0.0
        merged: list[str] = []

        for i in range(len(stops) - 1):
            a = stops[i]
            b = stops[i + 1]
            d, seg = self.dijkstra(a, b)
            if d == math.inf or not seg:
                return math.inf, []
            total += d
            if not merged:
                merged.extend(seg)
            else:
                merged.extend(seg[1:])  # remove duplicate join city
        return total, merged

    def floyd_warshall(
        self,
    ) -> tuple[list[list[float]], list[list[int | None]], dict[str, int]]:
        """
        Returns:
        - dist: NxN shortest distances matrix
        - parent: NxN parent matrix (parent[i][j] is predecessor of j on shortest path i->j)
        - idx: mapping city -> index
        """
        cities = self.cities
        n = len(cities)
        idx = {c: i for i, c in enumerate(cities)}

        dist: list[list[float]] = [[math.inf for _ in range(n)] for _ in range(n)]
        parent: list[list[int | None]] = [[None for _ in range(n)] for _ in range(n)]

        for i in range(n):
            dist[i][i] = 0.0
            parent[i][i] = None

        for a, nbrs in self.adj.items():
            i = idx[a]
            for b, w in nbrs.items():
                j = idx[b]
                dist[i][j] = float(w)
                parent[i][j] = i

        for k in range(n):
            for i in range(n):
                dik = dist[i][k]
                if dik == math.inf:
                    continue
                for j in range(n):
                    alt = dik + dist[k][j]
                    if alt < dist[i][j]:
                        dist[i][j] = alt
                        parent[i][j] = parent[k][j]
        return dist, parent, idx

    @staticmethod
    def reconstruct_path(
        start: str,
        end: str,
        parent: list[list[int | None]],
        idx: dict[str, int],
        cities: list[str],
    ) -> list[str]:
        if start not in idx or end not in idx:
            return []
        i = idx[start]
        j = idx[end]
        if i == j:
            return [start]
        if parent[i][j] is None:
            return []

        path_idx: list[int] = [j]
        cur = j
        while cur != i:
            p = parent[i][cur]
            if p is None:
                return []
            path_idx.append(p)
            cur = p
        path_idx.reverse()
        return [cities[t] for t in path_idx]

    def floyd_all_pairs_paths(
        self,
    ) -> tuple[list[list[float]], dict[tuple[str, str], list[str]]]:
        dist, parent, idx = self.floyd_warshall()
        paths: dict[tuple[str, str], list[str]] = {}
        for a in self.cities:
            for b in self.cities:
                if a == b:
                    paths[(a, b)] = [a]
                    continue
                path = self.reconstruct_path(a, b, parent, idx, self.cities)
                if path:
                    paths[(a, b)] = path
        return dist, paths

