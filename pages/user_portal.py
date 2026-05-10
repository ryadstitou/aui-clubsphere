import tkinter as tk
from tkinter import ttk, messagebox

from database.connection import get_connection
from pages import (
    BG, WHITE, DARK_BLUE, MID_BLUE, ACCENT,
    LIGHT_BLUE, BORDER, TEXT, SUBTEXT, RED, SUCCESS, _apply_style
)

_HEADER_SUBTEXT = "#94A3B8"


class UserPortalPage(tk.Frame):
    def __init__(self, parent, email, on_logout, reg=None):
        super().__init__(parent, bg=BG)
        _apply_style()
        self.email      = email.strip().lower()
        self.on_logout  = on_logout
        self.conn       = get_connection()
        self.cursor     = self.conn.cursor()
        self.student    = None
        self.profile_entries = {}

        self._load_student()
        if self.student is None and reg:
            self._auto_register(reg)
            self._load_student()

        self._build()
        self._fill_profile()
        self.load_clubs()
        self.load_memberships()

    # ── DB helpers ─────────────────────────────────────────────────
    def _load_student(self):
        self.cursor.execute(
            "SELECT stu_id, stu_fname, stu_lname, stu_email, "
            "stu_major, stu_year, stu_phone "
            "FROM student WHERE lower(stu_email) = %s",
            (self.email,),
        )
        self.student = self.cursor.fetchone()

    def _auto_register(self, data):
        try:
            self.cursor.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTRING(stu_id FROM 2) AS INT)), 0) + 1 "
                "FROM student WHERE stu_id ~ '^S[0-9]+$'"
            )
            next_id = self.cursor.fetchone()[0]
            stu_id  = f"S{next_id:03d}"
            year    = None
            if data.get("stu_year"):
                try:
                    year = int(data["stu_year"])
                except ValueError:
                    pass
            self.cursor.execute(
                "INSERT INTO student "
                "(stu_id, stu_fname, stu_lname, stu_email, stu_major, stu_year, stu_phone) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (
                    stu_id,
                    data.get("stu_fname", ""),
                    data.get("stu_lname", ""),
                    self.email,
                    data.get("stu_major", ""),
                    year,
                    data.get("stu_phone", ""),
                ),
            )
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror(
                "Registration Error",
                f"Could not complete registration:\n{e}")

    # ── Build UI ───────────────────────────────────────────────────
    def _build(self):
        self._build_header()

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=18)
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._build_profile_card(body)
        self._build_right_panel(body)

    def _build_header(self):
        header = tk.Frame(self, bg=DARK_BLUE, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=DARK_BLUE)
        left.pack(side="left", padx=22, pady=14)

        name = ""
        if self.student:
            name = f"{self.student[1]} {self.student[2]}"
        initials = "".join(p[0].upper() for p in name.split()[:2]) if name else "?"

        av = tk.Label(left, text=initials, bg=SUCCESS, fg=WHITE,
                      font=("Segoe UI", 13, "bold"), padx=10, pady=7)
        av.pack(side="left")

        title_col = tk.Frame(left, bg=DARK_BLUE, padx=12)
        title_col.pack(side="left")
        display = name if name else "New Student"
        tk.Label(title_col, text=display, bg=DARK_BLUE, fg=WHITE,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(title_col, text="Student Portal", bg=DARK_BLUE,
                 fg=_HEADER_SUBTEXT, font=("Segoe UI", 9)).pack(anchor="w")

        tk.Label(header, text=self.email, bg=MID_BLUE, fg=WHITE,
                 font=("Segoe UI", 9), padx=10, pady=4).pack(
                     side="left", pady=26)

        logout_btn = tk.Button(
            header, text="Logout", bg=RED, fg=WHITE,
            font=("Segoe UI", 10, "bold"), relief="flat",
            cursor="hand2", padx=18, pady=8,
            command=self.on_logout)
        logout_btn.pack(side="right", padx=22, pady=18)
        logout_btn.bind("<Enter>", lambda e: logout_btn.config(bg="#B91C1C"))
        logout_btn.bind("<Leave>", lambda e: logout_btn.config(bg=RED))

    def _build_profile_card(self, parent):
        card = tk.Frame(parent, bg=WHITE,
                        highlightbackground=BORDER, highlightthickness=1)
        card.grid(row=0, column=0, sticky="ns", padx=(0, 18))

        # Card header
        ch = tk.Frame(card, bg=SUCCESS, height=42)
        ch.pack(fill="x")
        ch.pack_propagate(False)
        tk.Label(ch, text="Profile", bg=SUCCESS, fg=WHITE,
                 font=("Segoe UI", 11, "bold"), padx=16).pack(
                     side="left", pady=10)

        form = tk.Frame(card, bg=WHITE, padx=18, pady=16)
        form.pack(fill="x")

        fields = [
            ("Student ID",  "stu_id"),
            ("First Name",  "stu_fname"),
            ("Last Name",   "stu_lname"),
            ("Email",       "stu_email"),
            ("Major",       "stu_major"),
            ("Year",        "stu_year"),
            ("Phone",       "stu_phone"),
        ]
        for label, key in fields:
            tk.Label(form, text=label, bg=WHITE, fg=SUBTEXT,
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(10, 2))
            box = tk.Frame(form, bg=BORDER, padx=1, pady=1)
            box.pack(fill="x")
            ent = tk.Entry(box, bg=WHITE, fg=TEXT, relief="flat",
                           font=("Segoe UI", 10), width=28)
            ent.pack(fill="x", ipady=7)
            ent.bind("<FocusIn>",  lambda e, f=box: f.config(bg=ACCENT))
            ent.bind("<FocusOut>", lambda e, f=box: f.config(bg=BORDER))
            self.profile_entries[key] = ent

        self.profile_entries["stu_email"].insert(0, self.email)

        tk.Label(form,
                 text="Existing accounts: update info below.\n"
                      "New accounts: fill in all fields and save.",
                 bg=WHITE, fg=SUBTEXT, wraplength=240,
                 justify="left", font=("Segoe UI", 8)).pack(
                     anchor="w", pady=(14, 6))

        save_btn = tk.Button(
            form, text="Save Profile", bg=ACCENT, fg=WHITE,
            font=("Segoe UI", 10, "bold"), relief="flat",
            cursor="hand2", padx=16, pady=9,
            command=self.save_profile)
        save_btn.pack(fill="x", pady=(4, 0))
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#2563EB"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=ACCENT))

    def _build_right_panel(self, parent):
        area = tk.Frame(parent, bg=BG)
        area.grid(row=0, column=1, sticky="nsew")
        area.rowconfigure(0, weight=1)
        area.rowconfigure(1, weight=1)
        area.columnconfigure(0, weight=1)

        # ── Available Clubs card ───────────────────────────────────
        clubs_card = tk.Frame(area, bg=WHITE,
                              highlightbackground=BORDER, highlightthickness=1)
        clubs_card.grid(row=0, column=0, sticky="nsew", pady=(0, 14))

        ch = tk.Frame(clubs_card, bg=ACCENT, height=40)
        ch.pack(fill="x")
        ch.pack_propagate(False)
        tk.Label(ch, text="Available Clubs", bg=ACCENT, fg=WHITE,
                 font=("Segoe UI", 11, "bold"), padx=14).pack(side="left", pady=10)

        for txt, clr, cmd in [
            ("Refresh",    MID_BLUE, self.refresh_all),
            ("Join Club",  SUCCESS,  self.join_selected_club),
        ]:
            b = tk.Button(ch, text=txt, bg=clr, fg=WHITE,
                          font=("Segoe UI", 9, "bold"), relief="flat",
                          cursor="hand2", padx=10, pady=4, command=cmd)
            b.pack(side="right", padx=(0, 8), pady=6)
            b.bind("<Enter>", lambda e, c=clr: e.widget.config(bg=self._darken(c)))
            b.bind("<Leave>", lambda e, c=clr: e.widget.config(bg=c))

        self.clubs_tree = self._tree(
            clubs_card,
            ["club_id", "club_name", "club_category", "active_members", "club_description"],
            [90, 190, 120, 110, 300],
        )

        # ── My Memberships card ────────────────────────────────────
        memb_card = tk.Frame(area, bg=WHITE,
                             highlightbackground=BORDER, highlightthickness=1)
        memb_card.grid(row=1, column=0, sticky="nsew")

        mh = tk.Frame(memb_card, bg=SUCCESS, height=40)
        mh.pack(fill="x")
        mh.pack_propagate(False)
        tk.Label(mh, text="My Memberships", bg=SUCCESS, fg=WHITE,
                 font=("Segoe UI", 11, "bold"), padx=14).pack(side="left", pady=10)

        lb = tk.Button(mh, text="Leave Club", bg=RED, fg=WHITE,
                       font=("Segoe UI", 9, "bold"), relief="flat",
                       cursor="hand2", padx=10, pady=4,
                       command=self.leave_selected_club)
        lb.pack(side="right", padx=(0, 8), pady=6)
        lb.bind("<Enter>", lambda e: lb.config(bg=self._darken(RED)))
        lb.bind("<Leave>", lambda e: lb.config(bg=RED))

        self.memberships_tree = self._tree(
            memb_card,
            ["memb_id", "club_name", "role_name", "memb_join_date", "memb_status"],
            [90, 220, 130, 130, 110],
        )

    def _card(self, parent, title, accent, row):
        card = tk.Frame(parent, bg=WHITE,
                        highlightbackground=BORDER, highlightthickness=1)
        card.grid(row=row, column=0, sticky="nsew",
                  pady=(0, 14) if row == 0 else 0)
        card.rowconfigure(1, weight=1)
        card.columnconfigure(0, weight=1)

        hdr = tk.Frame(card, bg=accent, height=40)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text=title, bg=accent, fg=WHITE,
                 font=("Segoe UI", 11, "bold"), padx=14).pack(side="left", pady=10)
        return card

    def _tree(self, parent, columns, widths):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(fill="both", expand=True)

        style = ttk.Style()
        style.configure("UP.Treeview",
                        background=WHITE, foreground=TEXT,
                        rowheight=32, fieldbackground=WHITE,
                        font=("Segoe UI", 10), borderwidth=0)
        style.configure("UP.Treeview.Heading",
                        background=DARK_BLUE, foreground=WHITE,
                        font=("Segoe UI", 9, "bold"),
                        relief="flat", padding=(8, 6))
        style.map("UP.Treeview",
                  background=[("selected", LIGHT_BLUE)],
                  foreground=[("selected", DARK_BLUE)])

        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            selectmode="browse", style="UP.Treeview")
        for col, width in zip(columns, widths):
            tree.heading(col, text=col.replace("_", " ").upper())
            tree.column(col, width=width, anchor="center", minwidth=70)

        vsb = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        tree.pack(fill="both", expand=True)
        return tree

    def _action_btn(self, parent, text, color, cmd, pad_left=0):
        btn = tk.Button(parent, text=text, bg=color, fg=WHITE,
                        font=("Segoe UI", 10, "bold"), relief="flat",
                        cursor="hand2", padx=16, pady=8, command=cmd)
        btn.pack(side="left", padx=(pad_left, 0))
        hover = self._darken(color)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))

    @staticmethod
    def _darken(hex_color):
        try:
            h = hex_color.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return f"#{max(0,r-26):02x}{max(0,g-26):02x}{max(0,b-26):02x}"
        except Exception:
            return hex_color

    # ── Profile form ───────────────────────────────────────────────
    def _fill_profile(self):
        if not self.student:
            self._generate_student_id()
            return
        keys = ["stu_id", "stu_fname", "stu_lname", "stu_email",
                "stu_major", "stu_year", "stu_phone"]
        for key, value in zip(keys, self.student):
            ent = self.profile_entries[key]
            ent.delete(0, tk.END)
            ent.insert(0, "" if value is None else str(value))
        self.profile_entries["stu_id"].config(state="disabled")
        self.profile_entries["stu_email"].config(state="disabled")

    def _generate_student_id(self):
        self.cursor.execute(
            "SELECT COALESCE(MAX(CAST(SUBSTRING(stu_id FROM 2) AS INT)), 0) + 1 "
            "FROM student WHERE stu_id ~ '^S[0-9]+$'"
        )
        next_id = self.cursor.fetchone()[0]
        ent = self.profile_entries["stu_id"]
        ent.delete(0, tk.END)
        ent.insert(0, f"S{next_id:03d}")

    def save_profile(self):
        data = {k: e.get().strip() for k, e in self.profile_entries.items()}
        if not data["stu_id"] or not data["stu_fname"] or \
                not data["stu_lname"] or not data["stu_email"]:
            messagebox.showwarning(
                "Missing Info",
                "Student ID, first name, last name, and email are required.")
            return
        try:
            year = int(data["stu_year"]) if data["stu_year"] else None
            if self.student:
                self.cursor.execute(
                    "UPDATE student SET stu_fname=%s, stu_lname=%s, "
                    "stu_major=%s, stu_year=%s, stu_phone=%s WHERE stu_id=%s",
                    (data["stu_fname"], data["stu_lname"],
                     data["stu_major"], year, data["stu_phone"],
                     self.student[0]),
                )
            else:
                self.cursor.execute(
                    "INSERT INTO student "
                    "(stu_id, stu_fname, stu_lname, stu_email, "
                    "stu_major, stu_year, stu_phone) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (data["stu_id"], data["stu_fname"], data["stu_lname"],
                     data["stu_email"], data["stu_major"], year, data["stu_phone"]),
                )
            self.conn.commit()
            self.email = data["stu_email"].lower()
            self._load_student()
            self._fill_profile()
            self.refresh_all()
            messagebox.showinfo("Saved", "Your profile has been saved.")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Save Error", str(e))

    # ── Data loaders ───────────────────────────────────────────────
    def refresh_all(self):
        self.load_clubs()
        self.load_memberships()

    def load_clubs(self):
        for row in self.clubs_tree.get_children():
            self.clubs_tree.delete(row)
        try:
            self.cursor.execute(
                "SELECT c.club_id, c.club_name, c.club_category, "
                "(SELECT COUNT(*) FROM membership m "
                " WHERE m.club_id = c.club_id AND m.memb_status = 'Active') AS active_members, "
                "c.club_description "
                "FROM club c ORDER BY c.club_name"
            )
            for row in self.cursor.fetchall():
                self.clubs_tree.insert("", "end", values=row)
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Load Error", f"Could not load clubs:\n{e}")

    def load_memberships(self):
        for row in self.memberships_tree.get_children():
            self.memberships_tree.delete(row)
        if not self.student:
            return
        try:
            self.cursor.execute(
                "SELECT m.memb_id, c.club_name, r.role_name, "
                "m.memb_join_date, m.memb_status "
                "FROM membership m "
                "JOIN club c ON c.club_id = m.club_id "
                "JOIN role r ON r.role_id = m.role_id "
                "WHERE m.stu_id = %s "
                "ORDER BY m.memb_join_date DESC, c.club_name",
                (self.student[0],),
            )
            for row in self.cursor.fetchall():
                self.memberships_tree.insert("", "end", values=row)
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Load Error", f"Could not load memberships:\n{e}")

    def _member_role_id(self):
        self.cursor.execute(
            "SELECT role_id FROM role WHERE lower(role_name) = 'member' LIMIT 1")
        row = self.cursor.fetchone()
        if row:
            return row[0]
        self.cursor.execute(
            "INSERT INTO role (role_name, role_description) "
            "VALUES ('Member', 'Regular club member') RETURNING role_id")
        return self.cursor.fetchone()[0]

    # ── Actions ────────────────────────────────────────────────────
    def join_selected_club(self):
        if not self.student:
            messagebox.showwarning(
                "Save Profile First",
                "Please save your profile before joining a club.")
            return
        sel = self.clubs_tree.focus()
        if not sel:
            messagebox.showwarning("No Club", "Please select a club first.")
            return
        club_id = self.clubs_tree.item(sel, "values")[0]
        try:
            self.cursor.execute(
                "SELECT 1 FROM membership WHERE stu_id = %s AND club_id = %s",
                (self.student[0], club_id),
            )
            if self.cursor.fetchone():
                messagebox.showerror(
                    "Already a Member",
                    "You have already joined this club.")
                return
            role_id = self._member_role_id()
            self.cursor.execute(
                "CALL sp_enroll_student(%s, %s, %s)",
                (self.student[0], club_id, role_id),
            )
            self.conn.commit()
            self.refresh_all()
            messagebox.showinfo("Joined", "You have joined the selected club.")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Join Error", str(e))

    def leave_selected_club(self):
        sel = self.memberships_tree.focus()
        if not sel:
            messagebox.showwarning(
                "No Membership", "Please select a membership first.")
            return
        values = self.memberships_tree.item(sel, "values")
        memb_id   = values[0]
        club_name = values[1]
        if not messagebox.askyesno(
                "Leave Club",
                f"Leave '{club_name}'?\nThis will remove your membership."):
            return
        try:
            self.cursor.execute(
                "DELETE FROM membership WHERE memb_id = %s",
                (memb_id,),
            )
            self.conn.commit()
            self.refresh_all()
            messagebox.showinfo("Left Club", f"You have left '{club_name}'.")
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Leave Error", str(e))

    def destroy(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception:
            pass
        super().destroy()
