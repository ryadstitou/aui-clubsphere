import tkinter as tk
from tkinter import ttk, messagebox
from database.connection import get_connection

# ── Palette ────────────────────────────────────────────────────────
BG        = "#F8FAFC"
WHITE     = "#FFFFFF"
DARK_BLUE = "#1E293B"
MID_BLUE  = "#334155"
ACCENT    = "#3B82F6"
ACCENT_DK = "#2563EB"
LIGHT_BLUE= "#EFF6FF"
BORDER    = "#E2E8F0"
TEXT      = "#1E293B"
SUBTEXT   = "#64748B"
RED       = "#EF4444"
BLUE      = "#2563EB"
SUCCESS   = "#10B981"
HEADER_BG = "#1E293B"

_STYLE_DONE = False


def _apply_style():
    global _STYLE_DONE
    if _STYLE_DONE:
        return
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("CS.Treeview",
                    background=WHITE, foreground=TEXT,
                    rowheight=34, fieldbackground=WHITE,
                    font=("Segoe UI", 10), borderwidth=0)
    style.configure("CS.Treeview.Heading",
                    background=DARK_BLUE, foreground=WHITE,
                    font=("Segoe UI", 9, "bold"),
                    relief="flat", padding=(10, 8))
    style.map("CS.Treeview",
              background=[("selected", LIGHT_BLUE)],
              foreground=[("selected", DARK_BLUE)])
    style.map("CS.Treeview.Heading",
              background=[("active", MID_BLUE)])
    _STYLE_DONE = True


# ══════════════════════════════════════════════════════════════════
#  BASE PAGE  —  full CRUD
# ══════════════════════════════════════════════════════════════════
class BasePage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.conn      = get_connection()
        self.cursor    = self.conn.cursor()
        self.entries   = {}
        self._sort_col = None
        self._sort_asc = True
        _apply_style()
        self._build()
        self.load_records()

    def _build(self):
        # ── Header ───────────────────────────────────────────────
        header = tk.Frame(self, bg=HEADER_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Frame(header, bg=ACCENT, width=5).pack(side="left", fill="y")
        inner = tk.Frame(header, bg=HEADER_BG)
        inner.pack(side="left", fill="y", padx=22, pady=12)
        tk.Label(inner, text=self.title_text, bg=HEADER_BG, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack(side="left")
        self.count_label = tk.Label(
            header, text="0 records",
            bg=ACCENT, fg=WHITE,
            font=("Segoe UI", 8, "bold"), padx=10, pady=4)
        self.count_label.pack(side="left", pady=20)

        # ── Body ─────────────────────────────────────────────────
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=18)

        # Form card
        form_card = tk.Frame(body, bg=WHITE,
                             highlightbackground=BORDER, highlightthickness=1)
        form_card.pack(side="left", fill="y", padx=(0, 16))

        fh = tk.Frame(form_card, bg=MID_BLUE, height=42)
        fh.pack(fill="x")
        fh.pack_propagate(False)
        tk.Label(fh, text="Entry Form", bg=MID_BLUE, fg=WHITE,
                 font=("Segoe UI", 11, "bold"), padx=16).pack(
                     side="left", pady=10)

        ff = tk.Frame(form_card, bg=WHITE, padx=18, pady=16)
        ff.pack(fill="both")

        for i, (label, col) in enumerate(self.fields):
            tk.Label(ff, text=label, bg=WHITE, fg=SUBTEXT,
                     font=("Segoe UI", 8, "bold"), anchor="w").grid(
                         row=i*2, column=0, sticky="w", pady=(10, 2))
            if hasattr(self, "dropdowns") and col in self.dropdowns:
                var = tk.StringVar()
                fb  = tk.Frame(ff, bg=BORDER, pady=1, padx=1)
                fb.grid(row=i*2+1, column=0, sticky="ew", pady=(0, 2))
                cb  = ttk.Combobox(fb, textvariable=var,
                                   values=self.dropdowns[col],
                                   state="readonly", width=22,
                                   font=("Segoe UI", 10))
                cb.pack()
                self.entries[col] = var
            else:
                fb  = tk.Frame(ff, bg=BORDER, pady=1, padx=1)
                fb.grid(row=i*2+1, column=0, sticky="ew", pady=(0, 2))
                ent = tk.Entry(fb, font=("Segoe UI", 10), width=24,
                               relief="flat", bg=WHITE, fg=TEXT,
                               insertbackground=ACCENT)
                ent.pack(ipady=6, padx=1, fill="x")
                ent.bind("<FocusIn>",  lambda e, f=fb: f.config(bg=ACCENT))
                ent.bind("<FocusOut>", lambda e, f=fb: f.config(bg=BORDER))
                self.entries[col] = ent

        # Action buttons
        bf = tk.Frame(form_card, bg=WHITE, pady=14, padx=18)
        bf.pack(fill="x")
        for i, (txt, color, cmd) in enumerate([
            ("Insert", ACCENT, self.insert_record),
            ("Update", BLUE,   self.update_record),
            ("Delete", RED,    self.delete_record),
            ("Clear",  MID_BLUE, self.clear_form),
        ]):
            r, c = divmod(i, 2)
            btn = tk.Button(bf, text=txt, bg=color, fg=WHITE,
                            font=("Segoe UI", 10, "bold"), relief="flat",
                            cursor="hand2", padx=14, pady=8, command=cmd)
            btn.grid(row=r, column=c, padx=3, pady=3, sticky="ew")
            bf.columnconfigure(c, weight=1)
            hover = self._darken(color)
            btn.bind("<Enter>", lambda e, b=btn, h=hover: b.config(bg=h))
            btn.bind("<Leave>", lambda e, b=btn, cl=color: b.config(bg=cl))

        # Table card
        tc = tk.Frame(body, bg=WHITE,
                      highlightbackground=BORDER, highlightthickness=1)
        tc.pack(side="left", fill="both", expand=True)

        th = tk.Frame(tc, bg=WHITE, pady=12, padx=18)
        th.pack(fill="x")
        tk.Label(th, text="Records", bg=WHITE, fg=DARK_BLUE,
                 font=("Segoe UI", 12, "bold")).pack(side="left")

        sf = tk.Frame(th, bg=WHITE)
        sf.pack(side="right")
        sb_wrap = tk.Frame(sf, bg=BORDER, padx=1, pady=1)
        sb_wrap.pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self.load_records())
        se = tk.Entry(sb_wrap, textvariable=self.search_var,
                      font=("Segoe UI", 10), relief="flat",
                      width=20, bg=WHITE, fg=TEXT)
        se.pack(ipady=6, padx=2)
        se.bind("<FocusIn>",  lambda e: sb_wrap.config(bg=ACCENT))
        se.bind("<FocusOut>", lambda e: sb_wrap.config(bg=BORDER))

        ref = tk.Button(sf, text="Refresh", bg=DARK_BLUE, fg=WHITE,
                        font=("Segoe UI", 9, "bold"), relief="flat",
                        cursor="hand2", padx=12, pady=6,
                        command=self.load_records)
        ref.pack(side="left", padx=(8, 0))
        ref.bind("<Enter>", lambda e: ref.config(bg=MID_BLUE))
        ref.bind("<Leave>", lambda e: ref.config(bg=DARK_BLUE))

        tk.Frame(tc, bg=BORDER, height=1).pack(fill="x")

        tf = tk.Frame(tc, bg=WHITE)
        tf.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tf, columns=self.columns,
                                  show="headings", selectmode="browse",
                                  style="CS.Treeview")
        for col in self.columns:
            self.tree.heading(col, text=f"  {col.upper()}  ",
                              command=lambda c=col: self._sort(c))
            self.tree.column(col, width=130, anchor="center", minwidth=80)
        self.tree.tag_configure("odd",  background=WHITE)
        self.tree.tag_configure("even", background="#F0F7FF")

        vsb = ttk.Scrollbar(tf, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(tf, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── Helpers ───────────────────────────────────────────────────
    @staticmethod
    def _darken(hex_color):
        try:
            h = hex_color.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            return f"#{max(0,r-26):02x}{max(0,g-26):02x}{max(0,b-26):02x}"
        except Exception:
            return hex_color

    def _get_values(self):
        return [
            v.get() if isinstance(v, tk.StringVar) else v.get()
            for _, col in self.fields
            for v in [self.entries[col]]
        ]

    def clear_form(self):
        for v in self.entries.values():
            v.set("") if isinstance(v, tk.StringVar) else v.delete(0, tk.END)

    def _on_select(self, _event):
        sel = self.tree.focus()
        if not sel:
            return
        values  = self.tree.item(sel, "values")
        col_map = {col: i for i, col in enumerate(self.columns)}
        self.clear_form()
        for _, col in self.fields:
            idx = col_map.get(col)
            if idx is not None and idx < len(values):
                v = self.entries[col]
                if isinstance(v, tk.StringVar):
                    v.set(str(values[idx]))
                else:
                    v.insert(0, str(values[idx]))

    def _sort(self, col):
        if self._sort_col == col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col, self._sort_asc = col, True
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        try:
            data.sort(key=lambda x: float(x[0]) if x[0] else 0,
                      reverse=not self._sort_asc)
        except ValueError:
            data.sort(key=lambda x: x[0].lower(), reverse=not self._sort_asc)
        for i, (_, k) in enumerate(data):
            self.tree.move(k, "", i)
            self.tree.item(k, tags=("even" if i % 2 == 0 else "odd",))

    # ── CRUD ──────────────────────────────────────────────────────
    def load_records(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            search = self.search_var.get().strip() if hasattr(self, "search_var") else ""
            query  = getattr(self, "select_query",
                             f"SELECT {', '.join(self.columns)} FROM {self.table_name}")
            if search and hasattr(self, "search_column"):
                query += (" AND " if "WHERE" in query.upper() else " WHERE ")
                query += f"CAST({self.search_column} AS TEXT) ILIKE %s"
                self.cursor.execute(query, (f"%{search}%",))
            else:
                self.cursor.execute(query)
            rows = self.cursor.fetchall()
            for i, row in enumerate(rows):
                self.tree.insert("", "end", values=row,
                                 tags=("even" if i % 2 == 0 else "odd",))
            self.count_label.config(
                text=f"  {len(rows)} record{'s' if len(rows) != 1 else ''}  ")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))
            self.conn.rollback()

    def insert_record(self):
        try:
            values = self._get_values()
            cols   = [col for _, col in self.fields]
            self.cursor.execute(
                f"INSERT INTO {self.table_name} ({', '.join(cols)}) "
                f"VALUES ({', '.join(['%s']*len(cols))})", values)
            self.conn.commit()
            self.load_records()
            self.clear_form()
            messagebox.showinfo("Success", "Record inserted successfully.")
        except Exception as e:
            messagebox.showerror("Insert Error", str(e))
            self.conn.rollback()

    def update_record(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a row first.")
            return
        try:
            values     = self._get_values()
            pk_value   = self.tree.item(sel, "values")[0]
            cols       = [col for _, col in self.fields]
            set_clause = ", ".join([f"{col} = %s" for col in cols])
            self.cursor.execute(
                f"UPDATE {self.table_name} SET {set_clause} WHERE {self.pk} = %s",
                values + [pk_value])
            self.conn.commit()
            self.load_records()
            messagebox.showinfo("Updated", "Record updated successfully.")
        except Exception as e:
            messagebox.showerror("Update Error", str(e))
            self.conn.rollback()

    def delete_record(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a row first.")
            return
        pk_value = self.tree.item(sel, "values")[0]
        if messagebox.askyesno("Confirm Delete",
                               f"Delete record '{pk_value}'?\nThis cannot be undone."):
            try:
                self.cursor.execute(
                    f"DELETE FROM {self.table_name} WHERE {self.pk} = %s",
                    (pk_value,))
                self.conn.commit()
                self.load_records()
                messagebox.showinfo("Deleted", "Record deleted.")
            except Exception as e:
                messagebox.showerror("Delete Error", str(e))
                self.conn.rollback()

    def destroy(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception:
            pass
        super().destroy()


# ══════════════════════════════════════════════════════════════════
#  VIEW PAGE  —  read-only joined views
# ══════════════════════════════════════════════════════════════════
class ViewPage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.conn      = get_connection()
        self.cursor    = self.conn.cursor()
        self._sort_col = None
        self._sort_asc = True
        _apply_style()
        self._build()
        self.load_records()

    def _build(self):
        PURPLE = "#8B5CF6"

        # Header
        header = tk.Frame(self, bg=HEADER_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Frame(header, bg=PURPLE, width=5).pack(side="left", fill="y")
        inner = tk.Frame(header, bg=HEADER_BG)
        inner.pack(side="left", fill="y", padx=22, pady=12)
        tk.Label(inner, text=self.title_text, bg=HEADER_BG, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack(side="left")
        tk.Label(header, text="VIEW", bg=PURPLE, fg=WHITE,
                 font=("Segoe UI", 8, "bold"), padx=8, pady=4).pack(
                     side="left", pady=20)
        self.count_label = tk.Label(
            header, text="0 records",
            bg=MID_BLUE, fg=WHITE,
            font=("Segoe UI", 8, "bold"), padx=10, pady=4)
        self.count_label.pack(side="left", pady=20, padx=8)

        # Subtitle bar
        sub = tk.Frame(self, bg=LIGHT_BLUE, height=34)
        sub.pack(fill="x")
        sub.pack_propagate(False)
        tk.Label(sub, text=f"  {self.subtitle}",
                 bg=LIGHT_BLUE, fg=DARK_BLUE,
                 font=("Segoe UI", 9, "italic"), padx=16).pack(side="left", pady=7)
        tk.Label(sub, text="Read-only  ·  Joined from multiple tables",
                 bg=LIGHT_BLUE, fg=SUBTEXT,
                 font=("Segoe UI", 8), padx=10).pack(side="right", pady=7)

        # Body
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=18)

        tc = tk.Frame(body, bg=WHITE,
                      highlightbackground=BORDER, highlightthickness=1)
        tc.pack(fill="both", expand=True)

        tb = tk.Frame(tc, bg=WHITE, pady=12, padx=18)
        tb.pack(fill="x")
        tk.Label(tb, text="Results", bg=WHITE, fg=DARK_BLUE,
                 font=("Segoe UI", 12, "bold")).pack(side="left")

        sf = tk.Frame(tb, bg=WHITE)
        sf.pack(side="right")
        sb_wrap = tk.Frame(sf, bg=BORDER, padx=1, pady=1)
        sb_wrap.pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *a: self.load_records())
        se = tk.Entry(sb_wrap, textvariable=self.search_var,
                      font=("Segoe UI", 10), relief="flat",
                      width=22, bg=WHITE, fg=TEXT)
        se.pack(ipady=6, padx=2)
        se.bind("<FocusIn>",  lambda e: sb_wrap.config(bg=ACCENT))
        se.bind("<FocusOut>", lambda e: sb_wrap.config(bg=BORDER))

        ref = tk.Button(sf, text="Refresh", bg=DARK_BLUE, fg=WHITE,
                        font=("Segoe UI", 9, "bold"), relief="flat",
                        cursor="hand2", padx=12, pady=6,
                        command=self.load_records)
        ref.pack(side="left", padx=(8, 0))
        ref.bind("<Enter>", lambda e: ref.config(bg=MID_BLUE))
        ref.bind("<Leave>", lambda e: ref.config(bg=DARK_BLUE))

        tk.Frame(tc, bg=BORDER, height=1).pack(fill="x")

        tf = tk.Frame(tc, bg=WHITE)
        tf.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(tf, columns=self.columns,
                                  show="headings", selectmode="browse",
                                  style="CS.Treeview")
        for col in self.columns:
            self.tree.heading(col, text=f"  {col.upper()}  ",
                              command=lambda c=col: self._sort(c))
            self.tree.column(col, width=150, anchor="center", minwidth=80)
        self.tree.tag_configure("odd",  background=WHITE)
        self.tree.tag_configure("even", background="#F0F7FF")

        vsb = ttk.Scrollbar(tf, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(tf, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        vsb.pack(side="right",  fill="y")
        hsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

    def load_records(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            search = self.search_var.get().strip()
            query  = f"SELECT {', '.join(self.columns)} FROM {self.view_name}"
            if search:
                query += f" WHERE CAST({self.search_column} AS TEXT) ILIKE %s"
                self.cursor.execute(query, (f"%{search}%",))
            else:
                self.cursor.execute(query)
            rows = self.cursor.fetchall()
            for i, row in enumerate(rows):
                self.tree.insert("", "end", values=row,
                                 tags=("even" if i % 2 == 0 else "odd",))
            self.count_label.config(
                text=f"  {len(rows)} record{'s' if len(rows) != 1 else ''}  ")
        except Exception as e:
            messagebox.showerror("Load Error", str(e))
            self.conn.rollback()

    def _sort(self, col):
        if self._sort_col == col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col, self._sort_asc = col, True
        data = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        try:
            data.sort(key=lambda x: float(x[0]) if x[0] else 0,
                      reverse=not self._sort_asc)
        except ValueError:
            data.sort(key=lambda x: x[0].lower(), reverse=not self._sort_asc)
        for i, (_, k) in enumerate(data):
            self.tree.move(k, "", i)
            self.tree.item(k, tags=("even" if i % 2 == 0 else "odd",))

    def destroy(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception:
            pass
        super().destroy()


# ══════════════════════════════════════════════════════════════════
#  PROCEDURE PAGE  —  calls a stored procedure
# ══════════════════════════════════════════════════════════════════
class ProcedurePage(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.conn    = get_connection()
        self.cursor  = self.conn.cursor()
        self.entries = {}
        self._build()

    def _build(self):
        AMBER = "#F59E0B"

        # Header
        header = tk.Frame(self, bg=HEADER_BG, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Frame(header, bg=AMBER, width=5).pack(side="left", fill="y")
        inner = tk.Frame(header, bg=HEADER_BG)
        inner.pack(side="left", fill="y", padx=22, pady=12)
        tk.Label(inner, text=self.title_text, bg=HEADER_BG, fg=WHITE,
                 font=("Segoe UI", 18, "bold")).pack(side="left")
        tk.Label(header, text="PROCEDURE", bg=AMBER, fg=WHITE,
                 font=("Segoe UI", 8, "bold"), padx=8, pady=4).pack(
                     side="left", pady=20)

        # Subtitle
        sub = tk.Frame(self, bg=LIGHT_BLUE, height=34)
        sub.pack(fill="x")
        sub.pack_propagate(False)
        tk.Label(sub, text=f"  {self.subtitle}",
                 bg=LIGHT_BLUE, fg=DARK_BLUE,
                 font=("Segoe UI", 9, "italic"), padx=16).pack(side="left", pady=7)

        # Centered card
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)

        card = tk.Frame(body, bg=WHITE,
                        highlightbackground=BORDER, highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Frame(card, bg=AMBER, height=5).pack(fill="x")

        ch = tk.Frame(card, bg=WHITE, padx=38, pady=22)
        ch.pack(fill="x")
        tk.Label(ch, text=f"CALL  {self.procedure_name}()",
                 bg=WHITE, fg=DARK_BLUE,
                 font=("Segoe UI", 14, "bold")).pack()
        tk.Label(ch, text=self.subtitle, bg=WHITE, fg=SUBTEXT,
                 font=("Segoe UI", 9)).pack(pady=(4, 0))

        tk.Frame(card, bg=BORDER, height=1).pack(fill="x")

        ff = tk.Frame(card, bg=WHITE, padx=38, pady=26)
        ff.pack()

        for i, (label, key) in enumerate(self.fields):
            tk.Label(ff, text=label, bg=WHITE, fg=SUBTEXT,
                     font=("Segoe UI", 8, "bold"), anchor="w").grid(
                         row=i*2, column=0, sticky="w", pady=(12, 2))
            if hasattr(self, "dropdowns") and key in self.dropdowns:
                var = tk.StringVar()
                fb  = tk.Frame(ff, bg=BORDER, pady=1, padx=1)
                fb.grid(row=i*2+1, column=0, sticky="ew")
                cb  = ttk.Combobox(fb, textvariable=var,
                                   values=self.dropdowns[key],
                                   state="readonly", width=28,
                                   font=("Segoe UI", 10))
                cb.pack()
                self.entries[key] = var
            else:
                fb  = tk.Frame(ff, bg=BORDER, pady=1, padx=1)
                fb.grid(row=i*2+1, column=0, sticky="ew")
                ent = tk.Entry(fb, font=("Segoe UI", 10), width=30,
                               relief="flat", bg=WHITE, fg=TEXT,
                               insertbackground=ACCENT)
                ent.pack(ipady=8, padx=1, fill="x")
                ent.bind("<FocusIn>",  lambda e, f=fb: f.config(bg=ACCENT))
                ent.bind("<FocusOut>", lambda e, f=fb: f.config(bg=BORDER))
                self.entries[key] = ent

        bf = tk.Frame(card, bg=WHITE, pady=22, padx=38)
        bf.pack(fill="x")

        exec_btn = tk.Button(
            bf, text="Execute Procedure",
            bg=DARK_BLUE, fg=WHITE,
            font=("Segoe UI", 11, "bold"),
            relief="flat", cursor="hand2",
            padx=26, pady=12,
            command=self._execute)
        exec_btn.pack(side="left", padx=(0, 10))
        exec_btn.bind("<Enter>", lambda e: exec_btn.config(bg=MID_BLUE))
        exec_btn.bind("<Leave>", lambda e: exec_btn.config(bg=DARK_BLUE))

        clr = tk.Button(bf, text="Clear", bg=BORDER, fg=SUBTEXT,
                        font=("Segoe UI", 10), relief="flat",
                        cursor="hand2", padx=20, pady=12,
                        command=self._clear)
        clr.pack(side="left")
        clr.bind("<Enter>", lambda e: clr.config(bg="#CBD5E1"))
        clr.bind("<Leave>", lambda e: clr.config(bg=BORDER))

        self.result_label = tk.Label(card, text="", bg=WHITE,
                                     font=("Segoe UI", 10), pady=12)
        self.result_label.pack()

    def _clear(self):
        for v in self.entries.values():
            v.set("") if isinstance(v, tk.StringVar) else v.delete(0, tk.END)
        self.result_label.config(text="", fg=TEXT)

    def _execute(self):
        try:
            params = [
                self.entries[k].get() if isinstance(self.entries[k], tk.StringVar)
                else self.entries[k].get()
                for k in self.param_keys
            ]
            placeholders = ", ".join(["%s"] * len(params))
            self.cursor.execute(
                f"CALL {self.procedure_name}({placeholders})", params)
            self.conn.commit()
            self.result_label.config(
                text="Procedure executed successfully.", fg=SUCCESS)
            messagebox.showinfo("Success",
                                f"{self.procedure_name} executed successfully.")
        except Exception as e:
            self.conn.rollback()
            self.result_label.config(text=f"Error: {e}", fg=RED)
            messagebox.showerror("Procedure Error", str(e))

    def destroy(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception:
            pass
        super().destroy()
