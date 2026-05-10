import tkinter as tk
from tkinter import ttk, messagebox

from pages import (
    students, clubs, roles, venues, sponsors,
    events, budgets, memberships, attendance, sponsorships
)
from pages.view_membership       import ViewMembershipPage
from pages.view_events           import ViewEventsPage
from pages.view_attendance       import ViewAttendancePage
from pages.view_sponsorship      import ViewSponsorshipPage
from pages.view_club_summary     import ViewClubSummaryPage
from pages.view_active_directory import ViewActiveDirectoryPage
from pages.view_advanced_audit   import ViewAdvancedAuditPage
from pages.view_budget_alerts    import ViewBudgetAlertsPage
from pages.proc_enroll           import EnrollStudentPage
from pages.proc_attendance       import RecordAttendancePage
from pages.proc_budget           import UpdateBudgetPage
from pages.proc_apply_sponsorship import ApplySponsorshipPage
from pages.functions_dashboard   import FunctionsDashboardPage
from pages.user_portal           import UserPortalPage

# ── Palette ────────────────────────────────────────────────────────
BG         = "#F8FAFC"
SIDEBAR    = "#1E293B"
SB_HOVER   = "#2D3F55"
SB_ACTIVE  = "#3B82F6"
WHITE      = "#FFFFFF"
SUBTEXT    = "#94A3B8"
TEXT       = "#1E293B"
ACCENT     = "#3B82F6"
ACCENT_DK  = "#2563EB"
SUCCESS    = "#10B981"
SUCCESS_DK = "#059669"
DANGER     = "#EF4444"
BORDER     = "#E2E8F0"
SECTION_C  = "#64748B"

PAGES = [
    ("Students",          students.StudentsPage,          "tables"),
    ("Clubs",             clubs.ClubsPage,                "tables"),
    ("Roles",             roles.RolesPage,                "tables"),
    ("Venues",            venues.VenuesPage,              "tables"),
    ("Sponsors",          sponsors.SponsorsPage,          "tables"),
    ("Events",            events.EventsPage,              "tables"),
    ("Budgets",           budgets.BudgetsPage,            "tables"),
    ("Memberships",       memberships.MembershipsPage,    "tables"),
    ("Attendance",        attendance.AttendancePage,      "tables"),
    ("Sponsorships",      sponsorships.SponsorshipsPage,  "tables"),
    ("Membership View",   ViewMembershipPage,             "views"),
    ("Event View",        ViewEventsPage,                 "views"),
    ("Attendance View",   ViewAttendancePage,             "views"),
    ("Sponsorship View",  ViewSponsorshipPage,            "views"),
    ("Club Summary",      ViewClubSummaryPage,            "views"),
    ("Active Directory",  ViewActiveDirectoryPage,        "views"),
    ("Functions",         FunctionsDashboardPage,         "functions"),
    ("Enroll Student",    EnrollStudentPage,              "procedures"),
    ("Record Attendance", RecordAttendancePage,           "procedures"),
    ("Update Budget",     UpdateBudgetPage,               "procedures"),
    ("Apply Sponsorship", ApplySponsorshipPage,           "procedures"),
    ("Audit Log",         ViewAdvancedAuditPage,          "triggers"),
    ("Budget Alerts",     ViewBudgetAlertsPage,           "triggers"),
]

PAGE_ICONS = {
    "Students": "👤",  "Clubs": "🏛",     "Roles": "🎭",
    "Venues": "📍",    "Sponsors": "💼",  "Events": "📅",
    "Budgets": "💰",   "Memberships": "🤝","Attendance": "✅",
    "Sponsorships": "💸","Membership View": "👥","Event View": "🗓",
    "Attendance View": "📊","Sponsorship View": "💳",
    "Club Summary": "📋","Active Directory": "🗂",
    "Functions": "⚡", "Enroll Student": "➕",
    "Record Attendance": "📝","Update Budget": "💲",
    "Apply Sponsorship": "🤑","Audit Log": "🔍","Budget Alerts": "🔔",
}

SECTION_META = {
    "tables":     ("TABLES",     "#3B82F6"),
    "views":      ("VIEWS",      "#8B5CF6"),
    "functions":  ("FUNCTIONS",  "#10B981"),
    "procedures": ("PROCEDURES", "#F59E0B"),
    "triggers":   ("TRIGGERS",   "#EF4444"),
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ClubSphere")
        self.geometry("1280x800")
        self.minsize(1024, 680)
        self.configure(bg=BG)
        self._active_btn = None
        self.page_frame  = None
        self._show_landing()

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()
        self._active_btn = None
        self.page_frame  = None
        self.unbind("<Return>")

    # ── Landing ────────────────────────────────────────────────────
    def _show_landing(self):
        self._clear()
        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True)

        top = tk.Frame(root, bg=SIDEBAR, height=80)
        top.pack(fill="x")
        top.pack_propagate(False)
        brand = tk.Frame(top, bg=SIDEBAR)
        brand.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(brand, text="ClubSphere", bg=SIDEBAR, fg=WHITE,
                 font=("Segoe UI", 26, "bold")).pack()
        tk.Label(brand, text="Al Akhawayn University  ·  Club Management System",
                 bg=SIDEBAR, fg=SUBTEXT, font=("Segoe UI", 9)).pack()

        center = tk.Frame(root, bg=BG)
        center.pack(fill="both", expand=True)
        wrap = tk.Frame(center, bg=BG)
        wrap.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(wrap, text="Choose your access type", bg=BG, fg=TEXT,
                 font=("Segoe UI", 17, "bold")).pack(pady=(0, 6))
        tk.Label(wrap, text="Select the portal that matches your role",
                 bg=BG, fg=SUBTEXT, font=("Segoe UI", 10)).pack(pady=(0, 38))

        cards = tk.Frame(wrap, bg=BG)
        cards.pack()
        self._landing_card(
            cards, col=0, accent=ACCENT, icon="⚙",
            title="Admin Dashboard",
            desc="Full system access\nManage clubs, students,\nevents, budgets and more.",
            btn_text="Admin Login  →",
            command=self._show_admin_login,
        )
        self._landing_card(
            cards, col=1, accent=SUCCESS, icon="🎓",
            title="Student Portal",
            desc="Student access\nJoin clubs, track events\nand manage memberships.",
            btn_text="Student Access  →",
            command=self._show_student_access,
        )

        tk.Label(root, text="CSC 3326  ·  Spring 2026  ·  Al Akhawayn University",
                 bg=BG, fg=SUBTEXT, font=("Segoe UI", 8)).pack(side="bottom", pady=14)

    def _landing_card(self, parent, col, accent, icon, title, desc, btn_text, command):
        card = tk.Frame(parent, bg=WHITE,
                        highlightbackground=BORDER, highlightthickness=1)
        card.grid(row=0, column=col, padx=20, pady=4)

        tk.Frame(card, bg=accent, height=6).pack(fill="x")

        body = tk.Frame(card, bg=WHITE, padx=44, pady=34)
        body.pack()
        tk.Label(body, text=icon, bg=WHITE, font=("Segoe UI", 46)).pack()
        tk.Label(body, text=title, bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(pady=(10, 6))
        tk.Label(body, text=desc, bg=WHITE, fg=SUBTEXT,
                 font=("Segoe UI", 9), justify="center").pack(pady=(0, 26))

        btn = tk.Button(body, text=btn_text, bg=accent, fg=WHITE,
                        font=("Segoe UI", 10, "bold"), relief="flat",
                        cursor="hand2", padx=28, pady=12, command=command)
        btn.pack(fill="x")
        hover = self._darken(accent)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=accent))

    # ── Admin login ────────────────────────────────────────────────
    def _show_admin_login(self):
        self._clear()
        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True)

        self._nav_bar(root, "Admin Login", self._show_landing)

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True)
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        card = tk.Frame(body, bg=WHITE,
                        highlightbackground=BORDER, highlightthickness=1)
        card.grid(row=0, column=0, padx=20, pady=20)

        tk.Frame(card, bg=ACCENT, height=6).pack(fill="x")

        form = tk.Frame(card, bg=WHITE, padx=58, pady=46)
        form.pack()
        tk.Label(form, text="⚙", bg=WHITE, fg=ACCENT,
                 font=("Segoe UI", 52)).pack()
        tk.Label(form, text="Admin Dashboard", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(8, 4))
        tk.Label(form, text="Enter your credentials to continue",
                 bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 9)).pack(pady=(0, 30))

        self.admin_user_var = tk.StringVar()
        self.admin_pass_var = tk.StringVar()
        self._field(form, "USERNAME", self.admin_user_var)
        self._field(form, "PASSWORD", self.admin_pass_var, show="*")

        btn = tk.Button(form, text="Sign In to Admin Dashboard",
                        bg=ACCENT, fg=WHITE, font=("Segoe UI", 11, "bold"),
                        relief="flat", cursor="hand2", padx=20, pady=13,
                        command=self._login_admin)
        btn.pack(fill="x", pady=(30, 0))
        btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT_DK))
        btn.bind("<Leave>", lambda e: btn.config(bg=ACCENT))

        self.bind("<Return>", lambda e: self._login_admin())

    # ── Student access ─────────────────────────────────────────────
    def _show_student_access(self):
        self._clear()
        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True)

        self._nav_bar(root, "Student Portal", self._show_landing)

        outer = tk.Frame(root, bg=BG)
        outer.pack(fill="both", expand=True)
        outer.rowconfigure(0, weight=1)
        outer.columnconfigure(0, weight=1)

        card = tk.Frame(outer, bg=WHITE,
                        highlightbackground=BORDER, highlightthickness=1)
        card.grid(row=0, column=0, padx=20, pady=20)

        tk.Frame(card, bg=SUCCESS, height=6).pack(fill="x")

        head = tk.Frame(card, bg=WHITE, padx=52, pady=32)
        head.pack(fill="x")
        tk.Label(head, text="🎓", bg=WHITE, font=("Segoe UI", 42)).pack()
        tk.Label(head, text="Student Portal", bg=WHITE, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(8, 4))
        tk.Label(head, text="Sign in or create your student account",
                 bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 9)).pack()

        tab_wrap = tk.Frame(head, bg=BORDER, padx=3, pady=3)
        tab_wrap.pack(fill="x", pady=(22, 0))

        self._tab_login = tk.Button(
            tab_wrap, text="Sign In", bg=SUCCESS, fg=WHITE,
            font=("Segoe UI", 10, "bold"), relief="flat",
            cursor="hand2", padx=24, pady=9,
            command=lambda: self._switch_tab("login"))
        self._tab_login.pack(side="left", fill="x", expand=True)

        self._tab_reg = tk.Button(
            tab_wrap, text="Register", bg=WHITE, fg=SUBTEXT,
            font=("Segoe UI", 10), relief="flat",
            cursor="hand2", padx=24, pady=9,
            command=lambda: self._switch_tab("register"))
        self._tab_reg.pack(side="left", fill="x", expand=True)

        self._form_area = tk.Frame(card, bg=WHITE)
        self._form_area.pack(fill="x", padx=52, pady=(0, 32))

        self.user_email_var = tk.StringVar()
        self.reg_vars = {k: tk.StringVar() for k in
                         ["stu_fname", "stu_lname", "stu_email",
                          "stu_major", "stu_year", "stu_phone"]}
        self._switch_tab("login")

    def _switch_tab(self, tab):
        for w in self._form_area.winfo_children():
            w.destroy()
        if tab == "login":
            self._tab_login.config(bg=SUCCESS, fg=WHITE, font=("Segoe UI", 10, "bold"))
            self._tab_reg.config(bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 10))
            self._build_login_form()
        else:
            self._tab_login.config(bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 10))
            self._tab_reg.config(bg=SUCCESS, fg=WHITE, font=("Segoe UI", 10, "bold"))
            self._build_register_form()

    def _build_login_form(self):
        f = self._form_area
        self._field(f, "AUI EMAIL ADDRESS", self.user_email_var)
        btn = tk.Button(f, text="Sign In  →", bg=SUCCESS, fg=WHITE,
                        font=("Segoe UI", 11, "bold"), relief="flat",
                        cursor="hand2", padx=20, pady=13,
                        command=self._login_user)
        btn.pack(fill="x", pady=(22, 0))
        btn.bind("<Enter>", lambda e: btn.config(bg=SUCCESS_DK))
        btn.bind("<Leave>", lambda e: btn.config(bg=SUCCESS))
        tk.Label(f, text="No account yet? Click Register above.",
                 bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 8)).pack(pady=(12, 0))

    def _build_register_form(self):
        f = self._form_area

        r1 = tk.Frame(f, bg=WHITE)
        r1.pack(fill="x")
        r1.columnconfigure(0, weight=1)
        r1.columnconfigure(1, weight=1)
        lf = tk.Frame(r1, bg=WHITE)
        lf.grid(row=0, column=0, sticky="ew", padx=(0, 7))
        rf = tk.Frame(r1, bg=WHITE)
        rf.grid(row=0, column=1, sticky="ew", padx=(7, 0))
        self._field(lf, "FIRST NAME",  self.reg_vars["stu_fname"])
        self._field(rf, "LAST NAME",   self.reg_vars["stu_lname"])

        self._field(f, "AUI EMAIL ADDRESS", self.reg_vars["stu_email"])

        r2 = tk.Frame(f, bg=WHITE)
        r2.pack(fill="x")
        r2.columnconfigure(0, weight=1)
        r2.columnconfigure(1, weight=1)
        lf2 = tk.Frame(r2, bg=WHITE)
        lf2.grid(row=0, column=0, sticky="ew", padx=(0, 7))
        rf2 = tk.Frame(r2, bg=WHITE)
        rf2.grid(row=0, column=1, sticky="ew", padx=(7, 0))
        self._field(lf2, "MAJOR",      self.reg_vars["stu_major"])
        self._field(rf2, "YEAR (1-6)", self.reg_vars["stu_year"])

        self._field(f, "PHONE NUMBER", self.reg_vars["stu_phone"])

        btn = tk.Button(f, text="Create Account  →", bg=SUCCESS, fg=WHITE,
                        font=("Segoe UI", 11, "bold"), relief="flat",
                        cursor="hand2", padx=20, pady=13,
                        command=self._do_register)
        btn.pack(fill="x", pady=(22, 0))
        btn.bind("<Enter>", lambda e: btn.config(bg=SUCCESS_DK))
        btn.bind("<Leave>", lambda e: btn.config(bg=SUCCESS))
        tk.Label(f, text="Already have an account? Click Sign In above.",
                 bg=WHITE, fg=SUBTEXT, font=("Segoe UI", 8)).pack(pady=(12, 0))

    # ── Shared field widget ────────────────────────────────────────
    def _field(self, parent, label, var, show=None):
        tk.Label(parent, text=label, bg=WHITE, fg=SUBTEXT,
                 font=("Segoe UI", 8, "bold"), anchor="w").pack(
                     anchor="w", pady=(14, 2))
        border = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        border.pack(fill="x")
        ent = tk.Entry(border, textvariable=var, show=show,
                       bg=WHITE, fg=TEXT, relief="flat",
                       font=("Segoe UI", 11), insertbackground=ACCENT)
        ent.pack(fill="x", ipady=9, padx=1)
        ent.bind("<FocusIn>",  lambda e: border.config(bg=ACCENT))
        ent.bind("<FocusOut>", lambda e: border.config(bg=BORDER))
        return ent

    def _nav_bar(self, parent, title, back_cmd):
        bar = tk.Frame(parent, bg=SIDEBAR, height=64)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        back = tk.Button(bar, text="← Back", bg=SIDEBAR, fg=SUBTEXT,
                         font=("Segoe UI", 10), relief="flat",
                         cursor="hand2", padx=22,
                         activebackground=SB_HOVER, activeforeground=WHITE,
                         command=back_cmd)
        back.pack(side="left", fill="y")
        back.bind("<Enter>", lambda e: back.config(fg=WHITE))
        back.bind("<Leave>", lambda e: back.config(fg=SUBTEXT))
        tk.Label(bar, text=title, bg=SIDEBAR, fg=WHITE,
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=4, pady=20)

    # ── Auth actions ───────────────────────────────────────────────
    def _login_admin(self):
        self.unbind("<Return>")
        if (self.admin_user_var.get().strip() == "admin" and
                self.admin_pass_var.get() == "nimda"):
            self._show_admin()
        else:
            messagebox.showerror("Login Failed", "Invalid admin credentials.")

    def _login_user(self):
        email = self.user_email_var.get().strip().lower()
        if "@" not in email or "." not in email:
            messagebox.showwarning("Invalid Email", "Please enter a valid email address.")
            return
        self._show_user_portal(email)

    def _do_register(self):
        data = {k: v.get().strip() for k, v in self.reg_vars.items()}
        if not data["stu_fname"] or not data["stu_lname"] or not data["stu_email"]:
            messagebox.showwarning(
                "Required Fields",
                "First name, last name, and email are required.")
            return
        email = data["stu_email"].lower()
        if "@" not in email or "." not in email:
            messagebox.showwarning("Invalid Email", "Please enter a valid email address.")
            return
        data["stu_email"] = email
        self._show_user_portal(email, reg=data)

    # ── Admin shell ────────────────────────────────────────────────
    def _show_admin(self):
        self._clear()
        self._build_admin_shell()
        self._show_page(0)

    def _show_user_portal(self, email, reg=None):
        self._clear()
        self.page_frame = UserPortalPage(self, email, self._show_landing, reg)
        self.page_frame.pack(fill="both", expand=True)

    def _build_admin_shell(self):
        sb_outer = tk.Frame(self, bg=SIDEBAR, width=248)
        sb_outer.pack(side="left", fill="y")
        sb_outer.pack_propagate(False)

        self._sb_canvas = tk.Canvas(sb_outer, bg=SIDEBAR,
                                    highlightthickness=0, width=248)
        self._sb_canvas.pack(side="left", fill="both", expand=True)

        self.sidebar = tk.Frame(self._sb_canvas, bg=SIDEBAR)
        self._sb_canvas.create_window((0, 0), window=self.sidebar, anchor="nw")
        self.sidebar.bind("<Configure>",
            lambda e: self._sb_canvas.configure(
                scrollregion=self._sb_canvas.bbox("all")))
        self._sb_canvas.bind("<MouseWheel>", self._sb_scroll)
        self.sidebar.bind("<MouseWheel>",    self._sb_scroll)

        # Logo
        logo = tk.Frame(self.sidebar, bg=SIDEBAR, pady=28)
        logo.pack(fill="x")
        logo.bind("<MouseWheel>", self._sb_scroll)
        tk.Label(logo, text="ClubSphere", bg=SIDEBAR, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack()
        tk.Label(logo, text="Admin Dashboard", bg=SIDEBAR, fg=SUBTEXT,
                 font=("Segoe UI", 9)).pack()

        tk.Frame(self.sidebar, bg="#334155", height=1).pack(
            fill="x", padx=14, pady=2)

        self.nav_buttons = []
        current_section  = None

        for i, (name, cls, section) in enumerate(PAGES):
            if section != current_section:
                current_section = section
                label, color = SECTION_META[section]

                sep = tk.Frame(self.sidebar, bg=SIDEBAR)
                sep.pack(fill="x", padx=12, pady=(10, 2))
                sep.bind("<MouseWheel>", self._sb_scroll)

                dot_row = tk.Frame(sep, bg=SIDEBAR)
                dot_row.pack(fill="x")
                dot_row.bind("<MouseWheel>", self._sb_scroll)
                tk.Label(dot_row, text="▸", bg=SIDEBAR, fg=color,
                         font=("Segoe UI", 9, "bold")).pack(side="left", padx=(6, 4))
                tk.Label(dot_row, text=label, bg=SIDEBAR, fg=color,
                         font=("Segoe UI", 8, "bold")).pack(side="left")

            icon = PAGE_ICONS.get(name, "·")
            btn  = tk.Button(
                self.sidebar, text=f"   {icon}  {name}",
                anchor="w", bg=SIDEBAR, fg="#CBD5E1",
                activebackground=SB_HOVER, activeforeground=WHITE,
                relief="flat", bd=0,
                font=("Segoe UI", 10), padx=10, pady=8,
                cursor="hand2",
                command=lambda idx=i: self._show_page(idx)
            )
            btn.pack(fill="x", padx=6, pady=1)
            btn.bind("<Enter>",
                lambda e, b=btn: b.config(bg=SB_HOVER, fg=WHITE)
                if b is not self._active_btn else None)
            btn.bind("<Leave>",
                lambda e, b=btn: b.config(bg=SIDEBAR, fg="#CBD5E1")
                if b is not self._active_btn else None)
            btn.bind("<MouseWheel>", self._sb_scroll)
            self.nav_buttons.append(btn)

        # Footer
        tk.Frame(self.sidebar, bg="#334155", height=1).pack(
            fill="x", padx=14, pady=(18, 4))
        tk.Label(self.sidebar, text="CSC 3326  ·  Spring 2026",
                 bg=SIDEBAR, fg=SECTION_C, font=("Segoe UI", 8)).pack(pady=8)

        logout = tk.Button(
            self.sidebar, text="   ⏏  Logout",
            anchor="w", bg="#2D3F55", fg="#CBD5E1",
            activebackground=DANGER, activeforeground=WHITE,
            relief="flat", bd=0,
            font=("Segoe UI", 10), padx=10, pady=10,
            cursor="hand2", command=self._show_landing)
        logout.pack(fill="x", padx=6, pady=(0, 14))
        logout.bind("<Enter>", lambda e: logout.config(bg=DANGER, fg=WHITE))
        logout.bind("<Leave>", lambda e: logout.config(bg="#2D3F55", fg="#CBD5E1"))

        self.content    = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.page_frame = None

    def _sb_scroll(self, event):
        self._sb_canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def _fix_tree_scroll(self, widget):
        for child in widget.winfo_children():
            if isinstance(child, ttk.Treeview):
                child.bind("<MouseWheel>",
                    lambda e, tv=child: tv.yview_scroll(
                        (-1 if e.delta > 0 else 1) *
                        max(1, abs(e.delta) // 120) * 3, "units"), add="")
            else:
                self._fix_tree_scroll(child)

    def _show_page(self, index):
        for btn in self.nav_buttons:
            btn.config(bg=SIDEBAR, fg="#CBD5E1", font=("Segoe UI", 10))
        self.nav_buttons[index].config(
            bg=SB_ACTIVE, fg=WHITE, font=("Segoe UI", 10, "bold"))
        self._active_btn = self.nav_buttons[index]

        if self.page_frame:
            self.page_frame.destroy()
        _, PageClass, _ = PAGES[index]
        self.page_frame = PageClass(self.content)
        self.page_frame.pack(fill="both", expand=True)
        self.after(150, lambda: self._fix_tree_scroll(self.page_frame))

    @staticmethod
    def _darken(hex_color):
        h = hex_color.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"#{max(0, r-26):02x}{max(0, g-26):02x}{max(0, b-26):02x}"


if __name__ == "__main__":
    app = App()
    app.mainloop()
