from ui import Button
import tkinter as tk
from tkinter import ttk

BG = "#F3F6FB"
NAVY = "#17233C"
BLUE = "#356AE6"
MUTED = "#65718A"

class ResultsScreen(tk.Frame):
    def __init__(self, master, report, on_home):
        super().__init__(master, bg=BG)
        self.report = report
        self.on_home = on_home
        self.build()

    def build(self):
        header = tk.Frame(self, bg=NAVY)
        header.pack(fill="x")
        tk.Label(header, text="Interview Performance Report", bg=NAVY, fg="white",
                 font=("Segoe UI", 20, "bold")).pack(side="left", padx=30, pady=20)
        Button(header, "Dashboard", self.on_home, "dark").pack(side="right", padx=30)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=45, pady=28)
        tk.Label(body, text=f"{self.report['category']} interview", bg=BG, fg=MUTED,
                 font=("Segoe UI", 11)).pack(anchor="w")
        score_card = tk.Frame(body, bg="white", highlightbackground="#E1E7F0", highlightthickness=1)
        score_card.pack(fill="x", pady=12)
        tk.Label(score_card, text=f"{self.report['score']} / 100", bg="white", fg=BLUE,
                 font=("Segoe UI", 32, "bold")).pack(pady=(18, 0))
        tk.Label(score_card, text=self.report["label"], bg="white", fg=NAVY,
                 font=("Segoe UI", 13, "bold")).pack(pady=(0, 18))

        tk.Label(body, text=f"{self.report['source']}  Time: {self.report['seconds']//60}m {self.report['seconds']%60}s", bg=BG, fg=MUTED, wraplength=850, justify="left").pack(anchor="w")
        tk.Label(body, text="Answer-by-answer feedback", bg=BG, fg=NAVY,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(12, 8))
        canvas = tk.Canvas(body, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG)
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        window = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        self.bind_all("<MouseWheel>", lambda e: canvas.winfo_exists() and canvas.yview_scroll(-1 if e.delta > 0 else 1, "units"))
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for i, (item, analysis) in enumerate(zip(self.report["answers"], self.report["analyses"]), 1):
            card = tk.Frame(inner, bg="white", highlightbackground="#E1E7F0", highlightthickness=1)
            card.pack(fill="x", pady=6, padx=2)
            tk.Label(card, text=f"{i}. {item['question']}", bg="white", fg=NAVY,
                     font=("Segoe UI", 10, "bold"), wraplength=850, justify="left").pack(anchor="w", padx=15, pady=(12, 5))
            tk.Label(card, text=f"Score: {analysis['score']}/100   |   Word count: {analysis['word_count']}   |   Fluency estimate: {analysis['fluency']}/100   |   Structure estimate: {analysis['structure']}/100",
                     bg="white", fg=BLUE, font=("Segoe UI", 9)).pack(anchor="w", padx=15)
            for tip in analysis["tips"]:
                tk.Label(card, text="• " + tip, bg="white", fg=MUTED,
                         font=("Segoe UI", 9), wraplength=850, justify="left").pack(anchor="w", padx=15, pady=2)
            tk.Label(card, text="Your answer: " + item["answer"], bg="white", fg="#39445A",
                     font=("Segoe UI", 9), wraplength=850, justify="left").pack(anchor="w", padx=15, pady=(5, 12))
