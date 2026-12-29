import tkinter as tk
from tkinter import messagebox
from dashboard import Dashboard
from database import init_db
from tkinter import ttk

BG = "#F3F6FB"
NAVY = "#17233C"
BLUE = "#356AE6"

class AIInterviewCoach(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AI Interview Coach")
        self.geometry("1100x720")
        self.minsize(900, 620)
        self.configure(bg=BG)
        init_db()
        ttk.Style(self).theme_use("clam")
        self.current_user = "Guest"
        self.show_dashboard()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        self.clear()
        Dashboard(self, on_start=self.show_interview, on_history=self.show_history).pack(fill="both", expand=True)

    def show_interview(self, cfg):
        from interview import InterviewScreen
        self.clear()
        InterviewScreen(self, cfg, on_home=self.show_dashboard, on_finished=self.show_results).pack(fill="both", expand=True)

    def show_results(self, report):
        from feedback import ResultsScreen
        self.clear()
        ResultsScreen(self, report, on_home=self.show_dashboard).pack(fill="both", expand=True)

    def show_history(self):
        from history import HistoryScreen
        self.clear()
        HistoryScreen(self, on_home=self.show_dashboard).pack(fill="both", expand=True)

if __name__ == "__main__":
    app = AIInterviewCoach()
    app.mainloop()
