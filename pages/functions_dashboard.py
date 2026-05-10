import tkinter as tk
from tkinter import messagebox

from database.connection import get_connection
from pages import BG, WHITE, DARK_BLUE, MID_BLUE, ACCENT, LIGHT_BLUE, BORDER, TEXT, SUBTEXT


class FunctionsDashboardPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.conn = get_connection()
        self.cursor = self.conn.cursor()
        self.club_var = tk.StringVar(value="C001")
        self.event_var = tk.StringVar(value="1")
        self.result_vars = {}
        self._build()
        self.run_functions()

    def _build(self):
        header = tk.Frame(self, bg=DARK_BLUE, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="Stored Functions",
            bg=DARK_BLUE,
            fg=WHITE,
            font=("Segoe UI", 20, "bold"),
            padx=28,
        ).pack(side="left", pady=10)
        tk.Label(
            header,
            text="FUNCTIONS",
            bg=ACCENT,
            fg=WHITE,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=3,
        ).pack(side="left", pady=20)

        sub = tk.Frame(self, bg=LIGHT_BLUE, height=36)
        sub.pack(fill="x")
        sub.pack_propagate(False)
        tk.Label(
            sub,
            text="  SELECT calls to stored functions with RETURN values, SELECT INTO, %TYPE, IF, and FOR loop logic",
            bg=LIGHT_BLUE,
            fg=DARK_BLUE,
            font=("Segoe UI", 9, "italic"),
            padx=20,
        ).pack(side="left", pady=8)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=18)

        controls = tk.Frame(body, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        controls.pack(fill="x")

        for label, var in (("Club ID", self.club_var), ("Event ID", self.event_var)):
            group = tk.Frame(controls, bg=WHITE, padx=14, pady=12)
            group.pack(side="left")
            tk.Label(group, text=label, bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 9)).pack(anchor="w")
            box = tk.Frame(group, bg=BORDER, padx=1, pady=1)
            box.pack()
            tk.Entry(box, textvariable=var, bg=WHITE, fg=TEXT, relief="flat", width=18, font=("Segoe UI", 10)).pack(ipady=6)

        btn = tk.Button(
            controls,
            text="Run Functions",
            bg=DARK_BLUE,
            fg=WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=9,
            command=self.run_functions,
        )
        btn.pack(side="left", padx=14)
        btn.bind("<Enter>", lambda e: btn.config(bg=MID_BLUE))
        btn.bind("<Leave>", lambda e: btn.config(bg=DARK_BLUE))

        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="both", expand=True, pady=(18, 0))
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)

        items = [
            ("fn_get_budget_remaining", "Remaining budget for the club"),
            ("fn_count_club_members", "Active members in the club"),
            ("fn_count_event_attendance", "Present attendance count for the event"),
            ("fn_total_sponsorship_amount", "Total sponsorship amount for the club"),
            ("fn_get_club_activity_summary", "Loop-built text summary for the club"),
        ]

        for i, (name, description) in enumerate(items):
            card = tk.Frame(grid, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8)
            tk.Label(card, text=name, bg=WHITE, fg=DARK_BLUE, font=("Segoe UI", 12, "bold"), padx=14, pady=8).pack(anchor="w")
            tk.Label(card, text=description, bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 9), padx=14).pack(anchor="w")
            value = tk.Label(card, text="", bg=WHITE, fg=TEXT, font=("Segoe UI", 10), wraplength=430, justify="left", padx=14, pady=12)
            value.pack(anchor="w", fill="x")
            self.result_vars[name] = value

    def run_functions(self):
        club_id = self.club_var.get().strip()
        event_id = self.event_var.get().strip()
        try:
            calls = [
                ("fn_get_budget_remaining", "SELECT fn_get_budget_remaining(%s)", (club_id,)),
                ("fn_count_club_members", "SELECT fn_count_club_members(%s)", (club_id,)),
                ("fn_count_event_attendance", "SELECT fn_count_event_attendance(%s)", (event_id,)),
                ("fn_total_sponsorship_amount", "SELECT fn_total_sponsorship_amount(%s)", (club_id,)),
                ("fn_get_club_activity_summary", "SELECT fn_get_club_activity_summary(%s)", (club_id,)),
            ]
            for name, query, params in calls:
                self.cursor.execute(query, params)
                value = self.cursor.fetchone()[0]
                self.result_vars[name].config(text=str(value))
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Function Error", str(e))

    def destroy(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception:
            pass
        super().destroy()
