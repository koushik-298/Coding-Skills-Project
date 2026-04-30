from __future__ import annotations

import math
import tkinter as tk
from tkinter import ttk, messagebox

import tkintermapview

from data import CITY_COORDS
from graph import Graph


class SmartRouteGUI:
    def __init__(self, root: tk.Tk, graph: Graph) -> None:
        self.root = root
        self.graph = graph

        self.root.title("Smart Route Optimizer")
        self.root.geometry("900x650")
        self.root.minsize(900, 650)

        self._markers: list[object] = []
        self._paths: list[object] = []

        self._stop_vars: list[tk.StringVar] = []
        self._stop_boxes: list[ttk.Combobox] = []

        self._build_layout()
        self._add_stop(default=self.graph.cities[0] if self.graph.cities else "")
        self._add_stop(default=self.graph.cities[1] if len(self.graph.cities) > 1 else "")

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root)
        container.pack(fill=tk.BOTH, expand=True)

        container.columnconfigure(0, weight=0)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)

        self.left = ttk.Frame(container, padding=12)
        self.left.grid(row=0, column=0, sticky="nsw")

        self.right = ttk.Frame(container, padding=8)
        self.right.grid(row=0, column=1, sticky="nsew")
        self.right.rowconfigure(0, weight=1)
        self.right.columnconfigure(0, weight=1)

        title = ttk.Label(self.left, text="Smart Route Optimizer", font=("Segoe UI", 16, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        self.stops_frame = ttk.LabelFrame(self.left, text="Stops", padding=10)
        self.stops_frame.pack(fill=tk.X)

        btn_row = ttk.Frame(self.left)
        btn_row.pack(fill=tk.X, pady=(10, 0))

        self.add_stop_btn = ttk.Button(btn_row, text="+ Add Stop", command=self.on_add_stop)
        self.add_stop_btn.pack(fill=tk.X)

        ttk.Separator(self.left).pack(fill=tk.X, pady=10)

        self.find_btn = ttk.Button(self.left, text="Find Shortest Route", command=self.on_find_shortest)
        self.find_btn.pack(fill=tk.X, pady=(0, 6))

        self.all_pairs_btn = ttk.Button(
            self.left, text="Show All Pairs (Floyd-Warshall)", command=self.on_show_all_pairs
        )
        self.all_pairs_btn.pack(fill=tk.X, pady=(0, 6))

        self.demo_btn = ttk.Button(self.left, text="Demo: Bad Route vs Dijkstra", command=self.on_demo)
        self.demo_btn.pack(fill=tk.X)

        ttk.Separator(self.left).pack(fill=tk.X, pady=10)

        self.result_var = tk.StringVar(value="Select stops and click “Find Shortest Route”.")
        self.result_label = ttk.Label(self.left, textvariable=self.result_var, wraplength=260, justify="left")
        self.result_label.pack(fill=tk.X)

        self.map_widget = tkintermapview.TkinterMapView(self.right, corner_radius=0)
        self.map_widget.grid(row=0, column=0, sticky="nsew")
        self.map_widget.set_position(20.5, 78.9)
        self.map_widget.set_zoom(5)

    def _add_stop(self, default: str = "") -> None:
        var = tk.StringVar(value=default)
        values = self.graph.cities[:]
        box = ttk.Combobox(self.stops_frame, textvariable=var, values=values, state="readonly", width=24)
        box.pack(fill=tk.X, pady=4)
        if default and default in values:
            box.set(default)
        elif values:
            box.set(values[0])

        self._stop_vars.append(var)
        self._stop_boxes.append(box)

    def on_add_stop(self) -> None:
        self._add_stop(default=self.graph.cities[0] if self.graph.cities else "")

    def _get_stops(self) -> list[str]:
        stops = [v.get().strip() for v in self._stop_vars if v.get().strip()]
        # Drop consecutive duplicates (common when adding stops quickly).
        compact: list[str] = []
        for s in stops:
            if not compact or compact[-1] != s:
                compact.append(s)
        return compact

    def _clear_map_overlays(self) -> None:
        for m in self._markers:
            try:
                m.delete()
            except Exception:
                pass
        for p in self._paths:
            try:
                p.delete()
            except Exception:
                pass
        self._markers.clear()
        self._paths.clear()

    def _draw_route(self, path: list[str], color: str, width: int) -> None:
        coords: list[tuple[float, float]] = []
        for city in path:
            if city not in CITY_COORDS:
                continue
            lat, lon = CITY_COORDS[city]
            coords.append((lat, lon))
        if len(coords) < 2:
            return

        # Markers
        for city in path:
            if city not in CITY_COORDS:
                continue
            lat, lon = CITY_COORDS[city]
            marker = self.map_widget.set_marker(lat, lon, text=city)
            self._markers.append(marker)

        p = self.map_widget.set_path(coords, color=color, width=width)
        self._paths.append(p)

    def on_find_shortest(self) -> None:
        stops = self._get_stops()
        if len(stops) < 2:
            messagebox.showinfo("Need at least 2 stops", "Please select at least a start and destination.")
            return

        dist, path = self.graph.dijkstra_multi_stop(stops)
        if dist == math.inf or not path:
            messagebox.showerror("No route", "No route exists for the selected stops.")
            return

        self._clear_map_overlays()
        self._draw_route(path, color="blue", width=4)
        self.result_var.set(f"Total distance: {dist:.0f} km\nPath: " + " → ".join(path))

        # Center roughly on first city for a nicer view.
        start = path[0]
        if start in CITY_COORDS:
            self.map_widget.set_position(*CITY_COORDS[start])
            self.map_widget.set_zoom(5)

    def on_demo(self) -> None:
        stops = self._get_stops()
        if len(stops) < 2:
            messagebox.showinfo("Need at least 2 stops", "Select at least a start and destination for the demo.")
            return

        start, end = stops[0], stops[-1]
        d_best, best_path = self.graph.dijkstra(start, end)
        if d_best == math.inf or not best_path:
            messagebox.showerror("No route", "No route exists between the selected start and destination.")
            return

        # "Bad route": force the chosen intermediate stops in order (if any).
        bad_distance, bad_path = self.graph.dijkstra_multi_stop(stops)
        if bad_distance == math.inf or not bad_path:
            bad_distance = math.inf
            bad_path = stops[:]

        self._clear_map_overlays()
        if bad_path and len(bad_path) >= 2:
            self._draw_route(bad_path, color="red", width=3)
        self._draw_route(best_path, color="blue", width=5)

        bad_txt = "N/A" if bad_distance == math.inf else f"{bad_distance:.0f} km"
        self.result_var.set(
            "Demo\n"
            f"Bad route distance: {bad_txt}\n"
            f"Dijkstra (best) distance: {d_best:.0f} km\n"
            f"Bad path: {' → '.join(bad_path)}\n"
            f"Best path: {' → '.join(best_path)}"
        )

        if start in CITY_COORDS:
            self.map_widget.set_position(*CITY_COORDS[start])
            self.map_widget.set_zoom(5)

    def on_show_all_pairs(self) -> None:
        dist, paths = self.graph.floyd_all_pairs_paths()
        cities = self.graph.cities
        idx = {c: i for i, c in enumerate(cities)}

        win = tk.Toplevel(self.root)
        win.title("All Pairs Shortest Paths (Floyd-Warshall)")
        win.geometry("820x520")

        top = ttk.Frame(win, padding=10)
        top.pack(fill=tk.BOTH, expand=True)
        top.rowconfigure(0, weight=1)
        top.columnconfigure(0, weight=1)

        cols = ("from", "to", "distance_km", "path")
        tree = ttk.Treeview(top, columns=cols, show="headings")
        tree.grid(row=0, column=0, sticky="nsew")

        tree.heading("from", text="From")
        tree.heading("to", text="To")
        tree.heading("distance_km", text="Distance (km)")
        tree.heading("path", text="Path")

        tree.column("from", width=100, anchor="w")
        tree.column("to", width=100, anchor="w")
        tree.column("distance_km", width=110, anchor="e")
        tree.column("path", width=480, anchor="w")

        yscroll = ttk.Scrollbar(top, orient="vertical", command=tree.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        tree.configure(yscrollcommand=yscroll.set)

        # Fill rows (exclude identical pairs for brevity).
        for a in cities:
            for b in cities:
                if a == b:
                    continue
                i = idx[a]
                j = idx[b]
                d = dist[i][j]
                if d == math.inf:
                    continue
                path = paths.get((a, b), [])
                tree.insert("", "end", values=(a, b, f"{d:.0f}", " → ".join(path)))

