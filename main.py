from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from data import ensure_graph_csv
from graph import Graph


def main() -> None:
    csv_path = ensure_graph_csv("graph.csv")
    graph = Graph.load_from_csv(csv_path)

    try:
        from gui import SmartRouteGUI
    except ModuleNotFoundError as e:
        if getattr(e, "name", "") == "tkintermapview":
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Missing dependency",
                "This app requires tkintermapview.\n\n"
                "Install it with:\n"
                "  pip install tkintermapview\n\n"
                "Then re-run:\n"
                "  python main.py",
            )
            return
        raise

    root = tk.Tk()
    SmartRouteGUI(root, graph)
    root.mainloop()


if __name__ == "__main__":
    main()

