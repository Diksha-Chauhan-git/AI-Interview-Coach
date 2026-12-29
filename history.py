from ui import Button
import tkinter as tk
from tkinter import ttk
from database import get_reports

BG = "#F3F6FB"
NAVY = "#17233C"
MUTED = "#65718A"

class HistoryScreen(tk.Frame):
    def __init__(self, master, on_home):
        super().__init__(master, bg=BG)
        self.on_home = on_home
        self.build()

    def build(self):
        header = tk.Frame(self, bg=NAVY)
        header.pack(fill="x")
        tk.Label(header, text="Previous Interview Reports", bg=NAVY, fg="white",
                 font=("Segoe UI", 19, "bold")).pack(side="left", padx=30, pady=20)
        Button(header, "Dashboard", self.on_home, "dark").pack(side="right", padx=30)
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=45, pady=35)
        columns = ("date", "category", "score")
        table = ttk.Treeview(body, columns=columns, show="headings", height=16)
        table.heading("date", text="Date")
        table.heading("category", text="Interview type")
        table.heading("score", text="Score")
        table.column("date", width=280)
        table.column("category", width=200)
        table.column("score", width=120)
        table.pack(fill="both", expand=True)
        rows = get_reports()
        for _, created, category, score in rows:
            table.insert("", "end", values=(created, category, f"{score}/100"))
        if not rows:
            tk.Label(body, text="No reports yet. Complete a mock interview to see it here.",
                     bg=BG, fg=MUTED, font=("Segoe UI", 11)).pack(pady=20)
