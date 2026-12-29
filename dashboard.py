import tkinter as tk
from tkinter import ttk
from ui import Button
from database import get_reports

BG = "#F3F6FB"
CARD = "#FFFFFF"
NAVY = "#17233C"
MUTED = "#65718A"
BLUE = "#356AE6"

class Dashboard(tk.Frame):
    def __init__(self, master, on_start, on_history):
        super().__init__(master, bg=BG)
        self.on_start = on_start
        self.on_history = on_history
        self.build()

    def build(self):
        header = tk.Frame(self, bg=NAVY, height=78)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="AI Interview Coach", bg=NAVY, fg="white",
                 font=("Segoe UI", 21, "bold")).pack(side="left", padx=34, pady=20)
        tk.Label(header, text="PRACTICE  •  ANALYZE  •  IMPROVE", bg=NAVY, fg="#B9C8EA",
                 font=("Segoe UI", 9, "bold")).pack(side="right", padx=34)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=42, pady=35)
        tk.Label(body, text="Welcome to your interview practice studio",
                 bg=BG, fg=NAVY, font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(body, text="Build confidence with a mock interview and get an actionable performance report.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 11)).pack(anchor="w", pady=(8, 25))

        scores = [r[3] for r in get_reports()]
        stats = f"Interviews: {len(scores)}   Average: {round(sum(scores)/len(scores))}/100   Change since first: {scores[0]-scores[-1]:+d}" if scores else "No interviews yet. Your progress will appear here."
        tk.Label(body, text=stats, bg=BG, fg=NAVY, font=("Helvetica", 13, "bold")).pack(anchor="w", pady=(0, 10))

        hero = tk.Frame(body, bg=CARD, highlightbackground="#E1E7F0", highlightthickness=1)
        hero.pack(fill="x", pady=(0, 22))
        left = tk.Frame(hero, bg=CARD)
        left.pack(side="left", fill="both", expand=True, padx=28, pady=28)
        tk.Label(left, text="Your next interview starts here", bg=CARD, fg=NAVY,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(left, text="Answer a set of practice questions. The app can capture your video,\nrecord audio (if dependencies are installed), and assess your written/transcribed answers.",
                 bg=CARD, fg=MUTED, justify="left", font=("Segoe UI", 10), pady=10).pack(anchor="w")
        Button(left, "Start a mock interview", self.choose_category).pack(anchor="w", pady=(10, 0))
        right = tk.Frame(hero, bg="#EAF0FF", width=190, height=160)
        right.pack(side="right", padx=28, pady=25)
        right.pack_propagate(False)
        tk.Label(right, text="AI", bg="#EAF0FF", fg=BLUE, font=("Segoe UI", 42, "bold")).pack(expand=True)
        tk.Label(right, text="INTERVIEW LAB", bg="#EAF0FF", fg=NAVY,
                 font=("Segoe UI", 9, "bold")).pack(pady=(0, 18))

        cards = tk.Frame(body, bg=BG)
        cards.pack(fill="x")
        items = [
            ("01", "Practice", "Answer role-based interview questions."),
            ("02", "Analyze", "Review answer quality and delivery signals."),
            ("03", "Improve", "Use feedback to prepare more effectively.")
        ]
        for number, title, desc in items:
            card = tk.Frame(cards, bg=CARD, highlightbackground="#E1E7F0", highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 12), ipady=16)
            tk.Label(card, text=number, bg=CARD, fg=BLUE, font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=18, pady=(12, 5))
            tk.Label(card, text=title, bg=CARD, fg=NAVY, font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=18)
            tk.Label(card, text=desc, bg=CARD, fg=MUTED, wraplength=220, justify="left",
                     font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(6, 8))
        Button(body, "View previous reports", self.on_history, "soft").pack(anchor="w", pady=20)

    def choose_category(self):
        win = tk.Toplevel(self, bg=BG, padx=24, pady=18)
        win.title("Set up your interview")
        win.transient(self.winfo_toplevel())
        win.grab_set()
        fields = [("category", "Interview type", ["HR", "Technical", "Behavioral", "General", "Custom"]),
                  ("role", "Job role", "Software Developer"),
                  ("level", "Experience", ["Fresher", "1-3 years", "4+ years"]),
                  ("difficulty", "Difficulty", ["Easy", "Medium", "Hard"]),
                  ("count", "Questions", ["5", "3", "8"]),
                  ("minutes", "Time limit (min)", ["20", "10", "30"]),
                  ("language", "Language (Hindi needs API key)", ["English", "Hindi"]),
                  ("voice", "Voice (Hindi: female only)", ["Female", "Male"]),
                  ("rate", "Speaking speed", ["175", "145", "210"]),
                  ("notes", "Job description / custom focus", "")]
        values = {}
        for row, (key, label, options) in enumerate(fields):
            tk.Label(win, text=label, bg=BG, fg=NAVY).grid(row=row, column=0, sticky="w", pady=4)
            var = values[key] = tk.StringVar(value=options[0] if isinstance(options, list) else options)
            widget = (ttk.Combobox(win, textvariable=var, values=options, state="readonly") if isinstance(options, list)
                      else ttk.Entry(win, textvariable=var))
            widget.grid(row=row, column=1, sticky="ew", padx=(12, 0))

        def go():
            cfg = {k: v.get().strip() for k, v in values.items()}
            for key in ("count", "minutes", "rate"):
                cfg[key] = int(cfg[key])
            win.destroy()
            self.on_start(cfg)

        Button(win, "Continue to interview room", go).grid(row=len(fields), column=0, columnspan=2, pady=(14, 0))
