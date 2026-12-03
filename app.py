import tkinter as tk
import db
import frontend


class StockPulseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STOCKPULSE — Login")
        self.geometry("1280x800")
        self.minsize(1000, 660)
        self.configure(bg=frontend.NAVY_TOP)

        self.current_user = None
        self.data = {"suppliers": [], "items": [], "logs": []}
        self.db_ready = False
        self.db_error = ""
        self._active_view = None

        frontend.apply_styles(self)
        self._prepare_database()
        self.show_auth_screen()

    def _prepare_database(self):
        try:
            db.init_db()
            db.seed_sample_data()
            self.db_ready = True
            self.db_error = ""
        except db.InventoryError as err:
            self.db_ready = False
            self.db_error = str(err)

    def _mount_view(self, view_cls):
        if self._active_view is not None:
            if hasattr(self._active_view, "cleanup"):
                self._active_view.cleanup()
            self._active_view.destroy()
            self._active_view = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        view = view_cls(self, self)
        view.grid(row=0, column=0, sticky="nsew")
        self._active_view = view
        return view

    def show_auth_screen(self):
        self.current_user = None
        self.data = {"suppliers": [], "items": [], "logs": []}
        self.title("STOCKPULSE — Login & Sign Up")
        self.configure(bg=frontend.NAVY_TOP)
        self._mount_view(frontend.AuthView)

    def authenticate(self, username, password, signup=False):
        if not self.db_ready:
            self._prepare_database()
        if not self.db_ready:
            return f"MySQL unavailable: {self.db_error}"
        try:
            if signup:
                user = db.register_user(username, password)
            else:
                user = db.authenticate_user(username, password)
            self.current_user = user
            self.launch_dashboard()
            return ""
        except db.InventoryError as err:
            return str(err)

    def logout(self):
        self.show_auth_screen()

    def launch_dashboard(self):
        self.title("STOCKPULSE — Inventory Management")
        self.configure(bg=frontend.PAGE_BG)
        self._mount_view(frontend.DashboardView)

    def load_user_data(self):
        if not self.current_user:
            return self.data, "Not signed in."
        try:
            self.data = db.fetch_all(self.current_user["id"])
            return self.data, ""
        except db.InventoryError as err:
            return self.data, str(err)

    def add_supplier(self, name, contact, phone, email):
        if not self.current_user:
            return "Not signed in."
        try:
            db.add_supplier(self.current_user["id"], name, contact, phone, email)
            return ""
        except db.InventoryError as err:
            return str(err)

    def add_item(self, sku, name, category, supplier_id, quantity, reorder_level, unit_cost):
        if not self.current_user:
            return "Not signed in."
        try:
            db.add_item(
                self.current_user["id"],
                sku,
                name,
                category,
                supplier_id,
                quantity,
                reorder_level,
                unit_cost,
            )
            return ""
        except db.InventoryError as err:
            return str(err)

    def update_item(self, item_id, name, category, supplier_id, reorder_level, unit_cost):
        if not self.current_user:
            return "Not signed in."
        try:
            db.update_item(
                self.current_user["id"],
                item_id,
                name,
                category,
                supplier_id,
                reorder_level,
                unit_cost,
            )
            return ""
        except db.InventoryError as err:
            return str(err)

    def delete_item(self, item_id):
        if not self.current_user:
            return "Not signed in."
        try:
            db.delete_record(self.current_user["id"], "items", item_id)
            return ""
        except db.InventoryError as err:
            return str(err)

    def log_stock_movement(self, item_id, action_type, qty, unit_cost, notes):
        if not self.current_user:
            return "Not signed in."
        try:
            db.log_stock_movement(
                self.current_user["id"],
                item_id,
                action_type,
                qty,
                unit_cost,
                notes,
            )
            return ""
        except db.InventoryError as err:
            return str(err)

    def open_item_modal(self, edit_item=None):
        if not self.current_user:
            return
        on_saved = self._active_view.refresh_data if hasattr(self._active_view, "refresh_data") else None
        frontend.ItemDialog(
            self,
            self,
            self.data.get("suppliers", []),
            on_saved=on_saved,
            edit_item=edit_item,
        )

    def open_stock_modal(self, preselect_id=None, default_qty=1):
        if not self.current_user:
            return
        on_saved = self._active_view.refresh_data if hasattr(self._active_view, "refresh_data") else None
        frontend.StockMovementDialog(
            self,
            self,
            self.data.get("items", []),
            on_saved=on_saved,
            preselect_id=preselect_id,
            default_qty=default_qty,
        )


if __name__ == "__main__":
    StockPulseApp().mainloop()