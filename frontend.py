import csv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

NAVY_TOP = "#0449a6"
BLUE_CARD = "#1664c4"
BLUE_BTN = "#0b3161"
BLUE_BTN_HOVER = "#072245"
BLUE_SOFT = "#d6e6fa"
BLUE_PILL_BG = "#e7f1fd"

PAGE_BG = "#eef4fc"
WHITE = "#ffffff"
INK = "#0c2340"
MUTED = "#4b6584"
LINE = "#cfe0f5"

ALERT_BG = "#fdf2f4"
ALERT_BORDER = "#f5c2cc"
ALERT_RED = "#c81e3a"
ALERT_PILL = "#c81e3a"


def apply_styles(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "TButton",
        font=("Segoe UI", 10),
        padding=(12, 8),
        background=WHITE,
        foreground=INK,
        borderwidth=1,
        relief="solid",
    )
    style.map("TButton", background=[("active", BLUE_PILL_BG)])
    style.configure(
        "Navy.TButton",
        font=("Segoe UI Semibold", 10),
        padding=(14, 8),
        background=BLUE_BTN,
        foreground=WHITE,
        borderwidth=0,
    )
    style.map("Navy.TButton", background=[("active", BLUE_BTN_HOVER)])
    style.configure(
        "Danger.TButton",
        font=("Segoe UI Semibold", 10),
        padding=(12, 8),
        background=WHITE,
        foreground=ALERT_RED,
        borderwidth=1,
        relief="solid",
    )
    style.map("Danger.TButton", background=[("active", ALERT_BG)])
    style.configure("TCombobox", font=("Segoe UI", 10), padding=6)
    style.configure(
        "Treeview",
        rowheight=42,
        font=("Segoe UI", 10),
        background=WHITE,
        fieldbackground=WHITE,
        foreground=INK,
    )
    style.configure(
        "Treeview.Heading",
        font=("Segoe UI Semibold", 9),
        background="#f4f8fd",
        foreground=MUTED,
        relief="flat",
    )


class ItemDialog(tk.Toplevel):
    def __init__(self, parent, controller, suppliers, on_saved, edit_item=None):
        super().__init__(parent)
        self.controller = controller
        self.suppliers = suppliers
        self.on_saved = on_saved
        self.edit_item = edit_item

        self.title("Edit Item" if edit_item else "Add New Item")
        self.configure(bg=WHITE)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = tk.Frame(self, bg=WHITE, padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="Edit Item" if edit_item else "Add New Item",
            bg=WHITE,
            fg=INK,
            font=("Segoe UI Bold", 16),
        ).pack(anchor="w", pady=(0, 12))

        sku_var = tk.StringVar(value=str(edit_item["sku"]) if edit_item else "")
        name_var = tk.StringVar(value=str(edit_item["name"]) if edit_item else "")
        cat_var = tk.StringVar(value=str(edit_item["category"]) if edit_item else "General")
        qty_var = tk.StringVar(value=str(edit_item["quantity"]) if edit_item else "0")
        reorder_var = tk.StringVar(value=str(edit_item["reorder_level"]) if edit_item else "10")
        cost_var = tk.StringVar(value=str(edit_item["unit_cost"]) if edit_item else "0.00")

        sup_map = {"Unassigned": None}
        for s in suppliers:
            sup_map[f"{s['name']} (#{s['id']})"] = s["id"]
        sup_names = list(sup_map.keys())

        current_sup = "Unassigned"
        if edit_item and edit_item.get("supplier_id") is not None:
            current_sup = next(
                (label for label, sid in sup_map.items() if sid == edit_item["supplier_id"]),
                "Unassigned",
            )
        sup_var = tk.StringVar(value=current_sup)

        def add_field(label_text, widget):
            tk.Label(frame, text=label_text, bg=WHITE, fg=INK, font=("Segoe UI Semibold", 9)).pack(
                anchor="w", pady=(6, 2)
            )
            widget.pack(fill="x")

        sku_entry = ttk.Entry(frame, textvariable=sku_var, width=36)
        name_entry = ttk.Entry(frame, textvariable=name_var, width=36)
        cat_entry = ttk.Entry(frame, textvariable=cat_var, width=36)
        sup_combo = ttk.Combobox(frame, textvariable=sup_var, values=sup_names, state="readonly", width=34)
        qty_entry = ttk.Entry(frame, textvariable=qty_var, width=36)
        reorder_entry = ttk.Entry(frame, textvariable=reorder_var, width=36)
        cost_entry = ttk.Entry(frame, textvariable=cost_var, width=36)

        if not edit_item:
            add_field("SKU *", sku_entry)
        add_field("Item Name *", name_entry)
        add_field("Category", cat_entry)
        add_field("Supplier", sup_combo)
        if not edit_item:
            add_field("Opening Quantity *", qty_entry)
        add_field("Reorder Level *", reorder_entry)
        add_field("Unit Cost (₱) *", cost_entry)

        err_lbl = tk.Label(frame, text="", bg=WHITE, fg=ALERT_RED, font=("Segoe UI Semibold", 9), wraplength=280)
        err_lbl.pack(anchor="w", pady=(8, 4))

        def on_save():
            try:
                reorder_val = int(reorder_var.get().strip())
                cost_val = float(cost_var.get().strip())
                qty_val = int(qty_var.get().strip()) if not self.edit_item else 0
            except ValueError:
                err_lbl.config(text="Quantities must be whole numbers and unit cost must be a valid number.")
                return

            sup_id = sup_map.get(sup_var.get())
            if self.edit_item:
                err = self.controller.update_item(
                    self.edit_item["id"],
                    name_var.get(),
                    cat_var.get(),
                    sup_id,
                    reorder_val,
                    cost_val,
                )
            else:
                err = self.controller.add_item(
                    sku_var.get(),
                    name_var.get(),
                    cat_var.get(),
                    sup_id,
                    qty_val,
                    reorder_val,
                    cost_val,
                )

            if err:
                err_lbl.config(text=err)
                return

            self.destroy()
            if callable(self.on_saved):
                self.on_saved()

        btn_row = tk.Frame(frame, bg=WHITE)
        btn_row.pack(fill="x", pady=(12, 0))
        ttk.Button(btn_row, text="Save Changes", style="Navy.TButton", command=on_save).pack(side="right")
        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(side="right", padx=(0, 8))
        (name_entry if edit_item else sku_entry).focus_set()


class StockMovementDialog(tk.Toplevel):
    def __init__(self, parent, controller, items, on_saved, preselect_id=None, default_qty=1):
        super().__init__(parent)
        self.controller = controller
        self.items = items
        self.on_saved = on_saved

        self.title("Restock / Stock-Out")
        self.configure(bg=WHITE)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        frame = tk.Frame(self, bg=WHITE, padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Restock / Stock-Out", bg=WHITE, fg=INK, font=("Segoe UI Bold", 16)).pack(
            anchor="w", pady=(0, 12)
        )

        item_map = {}
        item_by_id = {}
        for i in items:
            label = f"{i['name']} [{i['sku']}] (Qty: {i['quantity']})"
            item_map[label] = i["id"]
            item_by_id[i["id"]] = i

        item_labels = list(item_map.keys())
        default_label = ""
        if preselect_id is not None:
            default_label = next((lbl for lbl, iid in item_map.items() if iid == preselect_id), "")
        if not default_label and item_labels:
            default_label = item_labels[0]

        initial_item = item_by_id.get(item_map.get(default_label))
        initial_cost = f"{float(initial_item['unit_cost']):.2f}" if initial_item else "0.00"

        item_var = tk.StringVar(value=default_label)
        action_var = tk.StringVar(value="RESTOCK")
        qty_var = tk.StringVar(value=str(max(1, int(default_qty))))
        cost_var = tk.StringVar(value=initial_cost)
        notes_var = tk.StringVar(value="")

        def add_field(label_text, widget):
            tk.Label(frame, text=label_text, bg=WHITE, fg=INK, font=("Segoe UI Semibold", 9)).pack(
                anchor="w", pady=(6, 2)
            )
            widget.pack(fill="x")

        item_combo = ttk.Combobox(frame, textvariable=item_var, values=item_labels, state="readonly", width=38)
        action_combo = ttk.Combobox(frame, textvariable=action_var, values=["RESTOCK", "STOCK_OUT"], state="readonly", width=38)
        qty_entry = ttk.Entry(frame, textvariable=qty_var, width=40)
        cost_entry = ttk.Entry(frame, textvariable=cost_var, width=40)
        notes_entry = ttk.Entry(frame, textvariable=notes_var, width=40)

        def on_item_selected(_=None):
            selected_item = item_by_id.get(item_map.get(item_var.get()))
            if selected_item is not None:
                cost_var.set(f"{float(selected_item['unit_cost']):.2f}")

        item_combo.bind("<<ComboboxSelected>>", on_item_selected)

        add_field("Item *", item_combo)
        add_field("Action Type *", action_combo)
        add_field("Quantity *", qty_entry)
        add_field("Unit Cost / Price (₱) *", cost_entry)
        add_field("Notes", notes_entry)

        err_lbl = tk.Label(frame, text="", bg=WHITE, fg=ALERT_RED, font=("Segoe UI Semibold", 9), wraplength=300)
        err_lbl.pack(anchor="w", pady=(8, 4))

        def on_submit():
            if not item_labels:
                err_lbl.config(text="No inventory items available.")
                return
            item_id = item_map.get(item_var.get())
            if item_id is None:
                err_lbl.config(text="Please select an item.")
                return
            try:
                qty_val = int(qty_var.get().strip())
                cost_val = float(cost_var.get().strip() or "0")
            except ValueError:
                err_lbl.config(text="Quantity must be a whole number and unit cost must be a valid number.")
                return

            err = self.controller.log_stock_movement(
                item_id,
                action_var.get(),
                qty_val,
                cost_val,
                notes_var.get(),
            )
            if err:
                err_lbl.config(text=err)
                return

            self.destroy()
            if callable(self.on_saved):
                self.on_saved()

        btn_row = tk.Frame(frame, bg=WHITE)
        btn_row.pack(fill="x", pady=(12, 0))
        ttk.Button(btn_row, text="Save Movement", style="Navy.TButton", command=on_submit).pack(side="right")
        ttk.Button(btn_row, text="Cancel", command=self.destroy).pack(side="right", padx=(0, 8))
        qty_entry.focus_set()


class AuthView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=NAVY_TOP)
        self.controller = controller
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    def _build(self):
        canvas = tk.Canvas(self, bg=NAVY_TOP, highlightthickness=0, bd=0)
        canvas.grid(row=0, column=0, sticky="nsew")

        def draw_backdrop(_=None):
            if not canvas.winfo_exists():
                return
            w = max(canvas.winfo_width(), 960)
            h = max(canvas.winfo_height(), 640)
            canvas.delete("decor")
            canvas.create_oval(
                w * 0.33, h * 0.06, w * 0.41, h * 0.18,
                outline="#1aa3d9", width=14, tags="decor",
            )
            canvas.create_line(
                w * 0.28, h * 0.44, w * 0.33, h * 0.37, w * 0.38, h * 0.43, w * 0.42, h * 0.35,
                fill="#56aef0", width=18, capstyle="round", joinstyle="round", tags="decor",
            )
            canvas.create_line(
                w * 0.31, h * 0.56, w * 0.34, h * 0.52, w * 0.37, h * 0.55,
                fill="#3d95e0", width=12, capstyle="round", joinstyle="round", tags="decor",
            )
            canvas.create_arc(
                w * 0.28, h * 0.58, w * 0.40, h * 0.78, start=40, extent=270,
                style="arc", outline="#287ad6", width=18, tags="decor",
            )
            canvas.create_line(
                w * 0.50, h * 0.22, w * 0.63, h * 0.36, w * 0.53, h * 0.54, w * 0.66, h * 0.72,
                fill="#0c3d82", width=18, capstyle="round", joinstyle="round", smooth=True, tags="decor",
            )
            canvas.create_line(
                w * 0.65, h * 0.58, w * 0.69, h * 0.54, w * 0.73, h * 0.58, w * 0.77, h * 0.54,
                fill="#2b7dd4", width=12, capstyle="round", joinstyle="round", tags="decor",
            )
            canvas.create_line(
                w * 0.74, h * 0.76, w * 0.80, h * 0.71, w * 0.86, h * 0.78, w * 0.93, h * 0.72,
                fill="#2f82db", width=20, capstyle="round", joinstyle="round", smooth=True, tags="decor",
            )

        card = tk.Frame(
            canvas, bg=BLUE_CARD, highlightbackground="#5796e3",
            highlightthickness=1, padx=34, pady=30,
        )
        card_window = canvas.create_window(0, 0, window=card, anchor="center")

        def center_card(event=None):
            if not canvas.winfo_exists():
                return
            w = event.width if event else canvas.winfo_width()
            h = event.height if event else canvas.winfo_height()
            canvas.coords(card_window, max(w // 2, 240), max(h // 2, 280))

        canvas.bind("<Configure>", lambda e: (draw_backdrop(e), center_card(e)))

        is_signup = tk.BooleanVar(value=False)
        show_pw = tk.BooleanVar(value=False)

        tk.Label(card, text="STOCKPULSE", bg=BLUE_CARD, fg=WHITE, font=("Segoe UI Bold", 20)).pack(pady=(0, 14))
        heading_lbl = tk.Label(card, text="Login", bg=BLUE_CARD, fg=WHITE, font=("Segoe UI Bold", 16), anchor="w")
        heading_lbl.pack(fill="x", pady=(0, 12))

        tk.Label(card, text="Username", bg=BLUE_CARD, fg=WHITE, font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 4))
        user_entry = tk.Entry(card, width=34, font=("Segoe UI", 10), bg=WHITE, fg=INK, relief="flat", bd=6)
        user_entry.pack(fill="x", pady=(0, 10))
        user_entry.insert(0, "admin")

        tk.Label(card, text="Password", bg=BLUE_CARD, fg=WHITE, font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 4))
        pw_box = tk.Frame(card, bg=WHITE)
        pw_box.pack(fill="x", pady=(0, 6))
        pw_entry = tk.Entry(pw_box, width=29, font=("Segoe UI", 10), bg=WHITE, fg=INK, relief="flat", bd=6, show="•")
        pw_entry.pack(side="left", fill="x", expand=True)
        pw_entry.insert(0, "StockPulse123!")

        def toggle_password():
            visible = not show_pw.get()
            show_pw.set(visible)
            pw_entry.config(show="" if visible else "•")
            eye_btn.config(text="🙈" if visible else "👁")

        eye_btn = tk.Button(
            pw_box, text="👁", bg=WHITE, fg=MUTED, relief="flat", bd=0,
            cursor="hand2", font=("Segoe UI", 9), command=toggle_password,
        )
        eye_btn.pack(side="right", padx=(0, 6))

        helper_lbl = tk.Label(
            card, text="Forgot Password?", bg=BLUE_CARD, fg=BLUE_SOFT,
            font=("Segoe UI", 8, "underline"), cursor="hand2",
        )
        helper_lbl.pack(anchor="w", pady=(0, 14))
        helper_lbl.bind(
            "<Button-1>",
            lambda _: messagebox.showinfo(
                "Demo Credentials",
                "Default demo login:\nUsername: admin\nPassword: StockPulse123!\n\nOr click 'Register for free' to create your own account with separate data.",
                parent=self,
            ),
        )

        error_lbl = tk.Label(
            card, text="", bg=BLUE_CARD, fg="#ffd2d2",
            font=("Segoe UI Semibold", 9), wraplength=270, justify="left",
        )
        error_lbl.pack(fill="x", pady=(0, 6))

        def submit_auth(_=None):
            err_msg = self.controller.authenticate(user_entry.get(), pw_entry.get(), signup=is_signup.get())
            if err_msg:
                error_lbl.config(text=err_msg)

        submit_btn = ttk.Button(card, text="Sign in", style="Navy.TButton", command=submit_auth)
        submit_btn.pack(fill="x", pady=(2, 16))
        pw_entry.bind("<Return>", submit_auth)
        user_entry.bind("<Return>", submit_auth)

        switch_row = tk.Frame(card, bg=BLUE_CARD)
        switch_row.pack()
        prompt_lbl = tk.Label(switch_row, text="Don't have an account yet? ", bg=BLUE_CARD, fg=BLUE_SOFT, font=("Segoe UI", 8))
        prompt_lbl.pack(side="left")
        switch_lbl = tk.Label(
            switch_row, text="Register for free", bg=BLUE_CARD, fg=WHITE,
            font=("Segoe UI Bold", 8, "underline"), cursor="hand2",
        )
        switch_lbl.pack(side="left")

        def toggle_mode(_=None):
            signup_mode = not is_signup.get()
            is_signup.set(signup_mode)
            error_lbl.config(text="")
            if signup_mode:
                heading_lbl.config(text="Sign Up")
                helper_lbl.config(text="Create a new user account")
                submit_btn.config(text="Create account")
                prompt_lbl.config(text="Already have an account? ")
                switch_lbl.config(text="Sign in")
                user_entry.delete(0, "end")
                pw_entry.delete(0, "end")
                user_entry.focus_set()
            else:
                heading_lbl.config(text="Login")
                helper_lbl.config(text="Forgot Password?")
                submit_btn.config(text="Sign in")
                prompt_lbl.config(text="Don't have an account yet? ")
                switch_lbl.config(text="Register for free")

        switch_lbl.bind("<Button-1>", toggle_mode)

        if not self.controller.db_ready and self.controller.db_error:
            error_lbl.config(text=f"MySQL not connected yet: {self.controller.db_error}")

        self.update_idletasks()
        center_card()


class DashboardView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=PAGE_BG)
        self.controller = controller
        self.active_tab = "inventory"
        self.search_var = tk.StringVar()
        self.category_var = tk.StringVar(value="All Categories")
        self._search_trace_id = None
        self._inventory_tree = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._build()
        self.refresh_data()

    def _unbind_search_trace(self):
        if self._search_trace_id is not None:
            try:
                self.search_var.trace_remove("write", self._search_trace_id)
            except tk.TclError:
                pass
            self._search_trace_id = None

    def cleanup(self):
        self._unbind_search_trace()
        self._inventory_tree = None

    def _build(self):
        topbar = tk.Frame(self, bg=NAVY_TOP, height=56)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.pack_propagate(False)

        tk.Label(topbar, text="STOCKPULSE", bg=NAVY_TOP, fg="#000000", font=("Segoe UI Bold", 15)).pack(
            side="left", padx=(24, 24)
        )

        self.nav_buttons = {}
        nav_items = [
            ("inventory", "Inventory"),
            ("alerts", "Low-Stock Alerts"),
            ("suppliers", "Suppliers"),
            ("logs", "Restock Logs"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                topbar, text=label, font=("Segoe UI Semibold", 10),
                relief="flat", bd=0, cursor="hand2", padx=14, pady=8,
                bg=BLUE_CARD if key == self.active_tab else NAVY_TOP,
                fg="#000000",
                activebackground=BLUE_CARD, activeforeground="#000000",
                command=lambda k=key: self.switch_tab(k),
            )
            btn.pack(side="left", padx=3, pady=9)
            self.nav_buttons[key] = btn

        right_bar = tk.Frame(topbar, bg=NAVY_TOP)
        right_bar.pack(side="right", padx=20)
        user = self.controller.current_user
        uname = f"@{user['username']}" if user else "User"
        tk.Label(right_bar, text=uname, bg=NAVY_TOP, fg="#000000", font=("Segoe UI Semibold", 9)).pack(
            side="left", padx=(0, 10)
        )
        tk.Button(
            right_bar, text="Log out", bg=BLUE_BTN, fg="#000000", relief="flat", bd=0,
            cursor="hand2", font=("Segoe UI Semibold", 9), padx=12, pady=6,
            command=self.controller.logout,
        ).pack(side="left")

        self.body = tk.Frame(self, bg=PAGE_BG)
        self.body.grid(row=1, column=0, sticky="nsew", padx=28, pady=20)
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_rowconfigure(2, weight=1)

        header = tk.Frame(self.body, bg=PAGE_BG)
        header.grid(row=0, column=0, sticky="ew")

        title_stack = tk.Frame(header, bg=PAGE_BG)
        title_stack.pack(side="left")
        self.page_title = tk.Label(title_stack, text="Inventory Management", bg=PAGE_BG, fg=INK, font=("Segoe UI Bold", 22))
        self.page_title.pack(anchor="w")
        self.page_subtitle = tk.Label(
            title_stack, text="Track and manage your goods inventory", bg=PAGE_BG, fg=MUTED, font=("Segoe UI", 10)
        )
        self.page_subtitle.pack(anchor="w")

        action_btns = tk.Frame(header, bg=PAGE_BG)
        action_btns.pack(side="right")
        ttk.Button(action_btns, text="Restock / Stock-Out", command=self.controller.open_stock_modal).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(action_btns, text="+ Add New Item", style="Navy.TButton", command=self.controller.open_item_modal).pack(
            side="left"
        )

        kpi_row = tk.Frame(self.body, bg=PAGE_BG)
        kpi_row.grid(row=1, column=0, sticky="ew", pady=16)
        self.kpi_vars = {}
        self.kpi_subs = {}
        kpi_defs = [
            ("total_items", "Total Items", "Across tracked SKUs", INK),
            ("total_value", "Total Value", "Current inventory value", INK),
            ("low_stock", "Low Stock Items", "Need restocking", ALERT_RED),
            ("categories", "Categories", "Product categories", INK),
        ]
        for idx, (key, title, sub, num_color) in enumerate(kpi_defs):
            kpi_row.grid_columnconfigure(idx, weight=1, uniform="kpi")
            card = tk.Frame(kpi_row, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=18, pady=14)
            card.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 8, 0 if idx == 3 else 8))

            top_line = tk.Frame(card, bg=WHITE)
            top_line.pack(fill="x")
            tk.Label(top_line, text=title, bg=WHITE, fg=INK, font=("Segoe UI Semibold", 10)).pack(side="left")
            icon_glyph = {"total_items": "▣", "total_value": "₱", "low_stock": "⚠", "categories": "↗"}[key]
            tk.Label(
                top_line, text=icon_glyph, bg=WHITE,
                fg=ALERT_RED if key == "low_stock" else BLUE_CARD, font=("Segoe UI Bold", 12),
            ).pack(side="right")

            val_var = tk.StringVar(value="0")
            self.kpi_vars[key] = val_var
            tk.Label(card, textvariable=val_var, bg=WHITE, fg=num_color, font=("Segoe UI Bold", 20)).pack(
                anchor="w", pady=(8, 2)
            )

            sub_var = tk.StringVar(value=sub)
            self.kpi_subs[key] = sub_var
            tk.Label(card, textvariable=sub_var, bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")

        self.content = tk.Frame(self.body, bg=PAGE_BG)
        self.content.grid(row=2, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(self.body, textvariable=self.status_var, bg=PAGE_BG, fg=MUTED, font=("Segoe UI", 9), anchor="w").grid(
            row=3, column=0, sticky="ew", pady=(10, 0)
        )

    def refresh_data(self):
        data, err = self.controller.load_user_data()
        if err:
            self.status_var.set(err)
            return

        items = data["items"]
        total_units = sum(int(i["quantity"]) for i in items)
        total_val = sum(float(i["total_value"]) for i in items)
        low_count = sum(1 for i in items if i["stock_status"] == "LOW STOCK")
        cats = sorted({(i["category"] or "General").strip() for i in items if i["category"]})

        self.kpi_vars["total_items"].set(f"{total_units:,}")
        self.kpi_subs["total_items"].set(f"Across {len(items)} products")
        self.kpi_vars["total_value"].set(f"₱{total_val:,.2f}")
        self.kpi_vars["low_stock"].set(str(low_count))
        self.kpi_vars["categories"].set(str(len(cats)))

        user = self.controller.current_user
        uname = user["username"] if user else "user"
        self.status_var.set(f"Signed in as @{uname} · Separate user data synced.")
        self.switch_tab(self.active_tab)

    def switch_tab(self, tab_key):
        self._unbind_search_trace()
        self._inventory_tree = None
        self.active_tab = tab_key
        meta = {
            "inventory": ("Inventory Management", "Track and manage your goods inventory"),
            "alerts": ("Low-Stock Alerts", "Items at or below reorder threshold requiring restock"),
            "suppliers": ("Suppliers", "Manage vendors supplying your inventory items"),
            "logs": ("Restock Logs", "Audit log of restock and stock-out movements"),
        }
        title, sub = meta[tab_key]
        self.page_title.config(text=title)
        self.page_subtitle.config(text=sub)

        for k, btn in self.nav_buttons.items():
            btn.config(
                bg=BLUE_CARD if k == tab_key else NAVY_TOP,
                fg="#000000",
            )

        for w in self.content.winfo_children():
            w.destroy()

        if tab_key == "inventory":
            self._render_inventory_panel()
        elif tab_key == "alerts":
            self._render_alerts_panel()
        elif tab_key == "suppliers":
            self._render_suppliers_panel()
        elif tab_key == "logs":
            self._render_logs_panel()

    def _render_inventory_panel(self):
        self._unbind_search_trace()
        items_data = self.controller.data["items"]

        panel = tk.Frame(self.content, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=20, pady=18)
        panel.grid(row=0, column=0, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(3, weight=1)

        tk.Label(panel, text="Inventory Items", bg=WHITE, fg=INK, font=("Segoe UI Bold", 14)).grid(
            row=0, column=0, sticky="w", pady=(0, 12)
        )

        filter_row = tk.Frame(panel, bg=WHITE)
        filter_row.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        filter_row.grid_columnconfigure(0, weight=1)

        search_entry = tk.Entry(
            filter_row, textvariable=self.search_var, font=("Segoe UI", 10),
            bg="#f8fbff", fg=INK, relief="solid", bd=1,
        )
        search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 12), ipady=6)

        cats = ["All Categories"] + sorted({(i["category"] or "General").strip() for i in items_data})
        if self.category_var.get() not in cats:
            self.category_var.set("All Categories")
        cat_combo = ttk.Combobox(filter_row, textvariable=self.category_var, values=cats, state="readonly", width=22)
        cat_combo.grid(row=0, column=1)

        low_items = [i for i in items_data if i["stock_status"] == "LOW STOCK"]
        if low_items:
            alert_card = tk.Frame(panel, bg=ALERT_BG, highlightbackground=ALERT_BORDER, highlightthickness=1, padx=14, pady=10)
            alert_card.grid(row=2, column=0, sticky="ew", pady=(0, 12))

            alert_top = tk.Frame(alert_card, bg=ALERT_BG)
            alert_top.pack(fill="x")
            tk.Label(alert_top, text="⚠  Low Stock Alert", bg=ALERT_BG, fg=ALERT_RED, font=("Segoe UI Semibold", 10)).pack(
                side="left"
            )

            pill_row = tk.Frame(alert_card, bg=ALERT_BG)
            pill_row.pack(fill="x", pady=(8, 0))
            for item in low_items[:8]:
                tk.Label(
                    pill_row, text=f"{item['name']} ({item['quantity']} left)",
                    bg=ALERT_PILL, fg=WHITE, font=("Segoe UI Semibold", 8), padx=10, pady=3,
                ).pack(side="left", padx=(0, 6))

        cols = ("name", "category", "quantity", "status", "price", "supplier", "value", "id")
        tree = ttk.Treeview(panel, columns=cols, show="headings", selectmode="browse")
        self._inventory_tree = tree

        headings = [
            ("name", "Name", 240),
            ("category", "Category", 130),
            ("quantity", "Quantity", 130),
            ("status", "Status", 110),
            ("price", "Unit Cost", 110),
            ("supplier", "Supplier", 180),
            ("value", "Total Value", 120),
            ("id", "ID", 60),
        ]
        for col, text, width in headings:
            tree.heading(col, text=text, anchor="w")
            tree.column(col, width=width, anchor="w")

        tree.tag_configure("low", background=ALERT_BG, foreground=ALERT_RED)
        tree.grid(row=3, column=0, sticky="nsew")

        empty_lbl = tk.Label(
            panel,
            text="No inventory items yet. Click '+ Add New Item' above to add your first item.",
            bg=WHITE, fg=MUTED, font=("Segoe UI", 10),
        )

        def populate_table(*_):
            target_tree = self._inventory_tree
            if target_tree is None or not target_tree.winfo_exists():
                return
            try:
                query = self.search_var.get().strip().lower()
                selected_cat = self.category_var.get()
                for row in target_tree.get_children():
                    target_tree.delete(row)

                matched = 0
                for item in self.controller.data["items"]:
                    cat = item["category"] or "General"
                    if selected_cat != "All Categories" and cat != selected_cat:
                        continue
                    haystack = f"{item['sku']} {item['name']} {cat} {item['supplier_name']}".lower()
                    if query and query not in haystack:
                        continue

                    matched += 1
                    is_low = item["stock_status"] == "LOW STOCK"
                    qty_text = f"{item['quantity']}  (min: {item['reorder_level']})"
                    status_text = "Low Stock" if is_low else "In Stock"
                    target_tree.insert(
                        "", "end", iid=str(item["id"]),
                        tags=("low",) if is_low else (),
                        values=[
                            f"{item['name']} [{item['sku']}]",
                            cat,
                            qty_text,
                            status_text,
                            f"₱{float(item['unit_cost']):,.2f}",
                            item["supplier_name"],
                            f"₱{float(item['total_value']):,.2f}",
                            item["id"],
                        ],
                    )

                if empty_lbl.winfo_exists():
                    if matched == 0:
                        if not self.controller.data["items"]:
                            empty_lbl.config(
                                text="No inventory items yet. Click '+ Add New Item' above to add your first item."
                            )
                        else:
                            empty_lbl.config(text="No items match your current search or category filter.")
                        empty_lbl.place(relx=0.5, rely=0.56, anchor="center")
                    else:
                        empty_lbl.place_forget()
            except tk.TclError:
                pass

        self._search_trace_id = self.search_var.trace_add("write", populate_table)
        cat_combo.bind("<<ComboboxSelected>>", populate_table)
        populate_table()

        action_bar = tk.Frame(panel, bg=WHITE)
        action_bar.grid(row=4, column=0, sticky="ew", pady=(12, 0))

        def get_selected_item():
            if not tree.winfo_exists():
                return None
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select Item", "Please select an item row first.", parent=self)
                return None
            return next((x for x in self.controller.data["items"] if str(x["id"]) == sel[0]), None)

        def edit_selected():
            item = get_selected_item()
            if item:
                self.controller.open_item_modal(edit_item=item)

        def delete_selected():
            item = get_selected_item()
            if item and messagebox.askyesno("Delete Item", f"Delete '{item['name']}' and its logs?", parent=self):
                err = self.controller.delete_item(item["id"])
                if err:
                    messagebox.showerror("Error", err, parent=self)
                else:
                    self.refresh_data()

        def export_csv():
            path = filedialog.asksaveasfilename(
                parent=self,
                defaultextension=".csv",
                initialfile="stockpulse_inventory.csv",
                filetypes=[("CSV files", "*.csv")],
            )
            if not path:
                return
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["ID", "SKU", "Name", "Category", "Supplier", "Quantity", "Reorder Level", "Unit Cost", "Total Value", "Status"]
                )
                for i in self.controller.data["items"]:
                    writer.writerow([
                        i["id"], i["sku"], i["name"], i["category"], i["supplier_name"],
                        i["quantity"], i["reorder_level"], i["unit_cost"], i["total_value"], i["stock_status"],
                    ])
            self.status_var.set(f"Exported inventory to {path}")

        ttk.Button(action_bar, text="Delete Selected", style="Danger.TButton", command=delete_selected).pack(side="right")
        ttk.Button(action_bar, text="Edit Selected", command=edit_selected).pack(side="right", padx=8)
        ttk.Button(action_bar, text="Export CSV", command=export_csv).pack(side="left")

    def _render_alerts_panel(self):
        panel = tk.Frame(self.content, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=20, pady=18)
        panel.grid(row=0, column=0, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        low_items = [i for i in self.controller.data["items"] if i["stock_status"] == "LOW STOCK"]
        tk.Label(
            panel, text=f"Low-Stock Reorder Queue ({len(low_items)} items)",
            bg=WHITE, fg=ALERT_RED if low_items else INK, font=("Segoe UI Bold", 14),
        ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        cols = ("id", "sku", "name", "supplier_name", "quantity", "reorder_level", "suggested", "unit_cost")
        tree = ttk.Treeview(panel, columns=cols, show="headings", selectmode="browse")
        for col, h in zip(cols, ["ID", "SKU", "Item Name", "Supplier", "Current Qty", "Reorder At", "Suggested Restock", "Unit Cost"]):
            tree.heading(col, text=h, anchor="w")
            tree.column(col, width=120, anchor="w")
        tree.tag_configure("low", background=ALERT_BG, foreground=ALERT_RED)
        tree.grid(row=1, column=0, sticky="nsew")

        if low_items:
            for item in low_items:
                suggested = max((int(item["reorder_level"]) * 2) - int(item["quantity"]), int(item["reorder_level"]))
                tree.insert("", "end", iid=str(item["id"]), tags=("low",), values=[
                    item["id"], item["sku"], item["name"], item["supplier_name"],
                    item["quantity"], item["reorder_level"], suggested, f"₱{float(item['unit_cost']):,.2f}",
                ])
        else:
            tk.Label(
                panel, text="No low-stock items right now. All tracked items are above their reorder levels.",
                bg=WHITE, fg=MUTED, font=("Segoe UI", 10),
            ).place(relx=0.5, rely=0.5, anchor="center")

        bar = tk.Frame(panel, bg=WHITE)
        bar.grid(row=2, column=0, sticky="ew", pady=(12, 0))

        def restock_now():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo("Select Item", "Select a low-stock item first.", parent=self)
                return
            item = next((x for x in low_items if str(x["id"]) == sel[0]), None)
            if item:
                suggested = max((int(item["reorder_level"]) * 2) - int(item["quantity"]), int(item["reorder_level"]))
                self.controller.open_stock_modal(preselect_id=item["id"], default_qty=suggested)

        ttk.Button(bar, text="Restock Selected", style="Navy.TButton", command=restock_now).pack(side="right")

    def _render_suppliers_panel(self):
        panel = tk.Frame(self.content, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=20, pady=18)
        panel.grid(row=0, column=0, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(2, weight=1)

        form = tk.Frame(panel, bg="#f8fbff", highlightbackground=LINE, highlightthickness=1, padx=12, pady=10)
        form.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        name_e = ttk.Entry(form, width=24)
        contact_e = ttk.Entry(form, width=18)
        phone_e = ttk.Entry(form, width=16)
        email_e = ttk.Entry(form, width=22)

        for lbl, w in [("Supplier:", name_e), ("Contact:", contact_e), ("Phone:", phone_e), ("Email:", email_e)]:
            tk.Label(form, text=lbl, bg="#f8fbff", fg=INK).pack(side="left")
            w.pack(side="left", padx=(4, 10))

        def on_add():
            err = self.controller.add_supplier(name_e.get(), contact_e.get(), phone_e.get(), email_e.get())
            if err:
                messagebox.showerror("Error", err, parent=self)
            else:
                self.refresh_data()

        ttk.Button(form, text="+ Add Supplier", style="Navy.TButton", command=on_add).pack(side="right")

        cols = ("id", "name", "contact_person", "phone", "email", "item_count")
        tree = ttk.Treeview(panel, columns=cols, show="headings", selectmode="browse")
        for col, h in zip(cols, ["ID", "Supplier Name", "Contact Person", "Phone", "Email", "Linked Items"]):
            tree.heading(col, text=h, anchor="w")
            tree.column(col, width=140, anchor="w")
        tree.grid(row=2, column=0, sticky="nsew")

        suppliers = self.controller.data["suppliers"]
        if suppliers:
            for s in suppliers:
                tree.insert("", "end", iid=str(s["id"]), values=[s[c] for c in cols])
        else:
            tk.Label(
                panel, text="No suppliers added yet. Use the form above to add your first supplier.",
                bg=WHITE, fg=MUTED, font=("Segoe UI", 10),
            ).place(relx=0.5, rely=0.56, anchor="center")

    def _render_logs_panel(self):
        panel = tk.Frame(self.content, bg=WHITE, highlightbackground=LINE, highlightthickness=1, padx=20, pady=18)
        panel.grid(row=0, column=0, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        tk.Label(panel, text="Restock & Stock-Out Logs", bg=WHITE, fg=INK, font=("Segoe UI Bold", 14)).grid(
            row=0, column=0, sticky="w", pady=(0, 12)
        )

        cols = ("id", "logged_at", "sku", "item_name", "action_type", "qty_change", "unit_cost", "notes")
        tree = ttk.Treeview(panel, columns=cols, show="headings", selectmode="browse")
        for col, h in zip(cols, ["ID", "Date & Time", "SKU", "Item Name", "Action", "Qty Change", "Unit Cost", "Notes"]):
            tree.heading(col, text=h, anchor="w")
            tree.column(col, width=120, anchor="w")
        tree.grid(row=1, column=0, sticky="nsew")

        logs = self.controller.data["logs"]
        if logs:
            for log in logs:
                tree.insert("", "end", iid=str(log["id"]), values=[
                    log["id"], log["logged_at"], log["sku"], log["item_name"],
                    log["action_type"], log["qty_change"], f"₱{float(log['unit_cost']):,.2f}", log["notes"],
                ])
        else:
            tk.Label(
                panel, text="No restock or stock-out logs recorded yet.",
                bg=WHITE, fg=MUTED, font=("Segoe UI", 10),
            ).place(relx=0.5, rely=0.5, anchor="center")