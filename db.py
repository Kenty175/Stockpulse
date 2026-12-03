import hashlib
import os
import secrets
import mysql.connector
from mysql.connector import Error


class InventoryError(Exception):
    """User-friendly database or validation error."""


def get_connection():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "inventory_db"),
            connection_timeout=5,
        )
        if conn.is_connected():
            return conn
    except Error as err:
        raise InventoryError(f"MySQL connection failed: {err}") from err
    raise InventoryError("Could not connect to MySQL.")


def _hash_password(password, salt_hex=None):
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return f"{salt.hex()}${digest.hex()}"


def _verify_password(password, stored_hash):
    if not stored_hash or "$" not in stored_hash:
        return False
    salt_hex, expected_hex = stored_hash.split("$", 1)
    computed = _hash_password(password, salt_hex).split("$", 1)[1]
    return secrets.compare_digest(computed, expected_hex)


def _drain_cursor(cur):
    try:
        while cur.with_rows:
            cur.fetchall()
            if not cur.nextset():
                break
    except Error:
        pass


def _ensure_user_columns(cur):
    cur.execute("SELECT id FROM users ORDER BY id ASC LIMIT 1")
    row = cur.fetchone()
    default_uid = row[0] if row else None

    for table in ("suppliers", "items", "restock_logs"):
        cur.execute(f"SHOW COLUMNS FROM {table} LIKE 'user_id'")
        has_col = cur.fetchone() is not None
        if not has_col:
            cur.execute(f"ALTER TABLE {table} ADD COLUMN user_id INT NULL AFTER id")
            if default_uid is not None:
                cur.execute(f"UPDATE {table} SET user_id = %s WHERE user_id IS NULL", (default_uid,))
            cur.execute(f"ALTER TABLE {table} MODIFY COLUMN user_id INT NOT NULL")
            cur.execute(
                f"ALTER TABLE {table} ADD CONSTRAINT fk_{table}_user "
                f"FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE"
            )

    cur.execute("SHOW INDEX FROM items WHERE Key_name = 'sku'")
    if cur.fetchone() is not None:
        cur.execute("ALTER TABLE items DROP INDEX sku")

    cur.execute("SHOW INDEX FROM items WHERE Key_name = 'uq_user_sku'")
    if cur.fetchone() is None:
        cur.execute("ALTER TABLE items ADD UNIQUE KEY uq_user_sku (user_id, sku)")


def init_db():
    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(80) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                name VARCHAR(120) NOT NULL,
                contact_person VARCHAR(100) DEFAULT '',
                phone VARCHAR(40) DEFAULT '',
                email VARCHAR(150) DEFAULT '',
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                sku VARCHAR(40) NOT NULL,
                name VARCHAR(140) NOT NULL,
                category VARCHAR(80) NOT NULL DEFAULT 'General',
                supplier_id INT,
                quantity INT NOT NULL DEFAULT 0,
                reorder_level INT NOT NULL DEFAULT 10,
                unit_cost DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
                UNIQUE KEY uq_user_sku (user_id, sku),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS restock_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                item_id INT NOT NULL,
                action_type ENUM('RESTOCK', 'STOCK_OUT') NOT NULL DEFAULT 'RESTOCK',
                qty_change INT NOT NULL,
                unit_cost DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
                notes VARCHAR(255) DEFAULT '',
                logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (item_id) REFERENCES items(id) ON DELETE CASCADE
            )
        """)
        _ensure_user_columns(cur)
        conn.commit()
    except Error as err:
        conn.rollback()
        raise InventoryError(f"Database initialization failed: {err}") from err
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def seed_sample_data():
    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] > 0:
            return

        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            ("admin", _hash_password("StockPulse123!")),
        )
        admin_id = cur.lastrowid

        cur.executemany(
            "INSERT INTO suppliers (user_id, name, contact_person, phone, email) VALUES (%s, %s, %s, %s, %s)",
            [
                (admin_id, "Northern Mindanao Agro Supply", "Elena Cruz", "0917-410-2201", "sales@nmagro.ph"),
                (admin_id, "Metro Cold Packaging Co.", "Marco Reyes", "0917-410-2202", "orders@metropack.ph"),
                (admin_id, "Pacific Office & Hardware", "Dina Santos", "0917-410-2203", "supply@pacifichw.ph"),
            ],
        )
        cur.execute("SELECT id, name FROM suppliers WHERE user_id = %s ORDER BY id", (admin_id,))
        sup_rows = cur.fetchall()
        sup_ids = [r[0] for r in sup_rows]

        cur.executemany(
            """
            INSERT INTO items (user_id, sku, name, category, supplier_id, quantity, reorder_level, unit_cost)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            [
                (admin_id, "SKU-1001", "Heavy-Duty Plastic Crates", "Packaging", sup_ids[1], 18, 25, 240.00),
                (admin_id, "SKU-1002", "Organic Fertilizer (50kg)", "Agriculture", sup_ids[0], 6, 15, 1150.00),
                (admin_id, "SKU-1003", "Thermal Shipping Liners", "Cold Chain", sup_ids[1], 42, 20, 85.00),
                (admin_id, "SKU-1004", "Digital Weighing Scale", "Equipment", sup_ids[2], 4, 5, 1890.00),
                (admin_id, "SKU-1005", "Barcode Sticker Rolls", "Office", sup_ids[2], 30, 12, 110.00),
            ],
        )
        cur.execute("SELECT id, quantity, unit_cost FROM items WHERE user_id = %s ORDER BY id LIMIT 3", (admin_id,))
        item_rows = cur.fetchall()

        if len(item_rows) >= 3:
            cur.executemany(
                """
                INSERT INTO restock_logs (user_id, item_id, action_type, qty_change, unit_cost, notes)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                [
                    (admin_id, item_rows[0][0], "RESTOCK", item_rows[0][1], item_rows[0][2], "Initial warehouse stock"),
                    (admin_id, item_rows[1][0], "RESTOCK", item_rows[1][1], item_rows[1][2], "Initial seasonal batch"),
                    (admin_id, item_rows[2][0], "RESTOCK", item_rows[2][1], item_rows[2][2], "Cold-chain prep delivery"),
                ],
            )
        conn.commit()
    except Error as err:
        conn.rollback()
        raise InventoryError(f"Seeding sample data failed: {err}") from err
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def authenticate_user(username, password):
    clean_user = (username or "").strip().lower()
    if not clean_user or not password:
        raise InventoryError("Please enter both username and password.")
    conn = get_connection()
    cur = conn.cursor(dictionary=True, buffered=True)
    try:
        cur.execute("SELECT id, username, password_hash FROM users WHERE LOWER(username) = %s", (clean_user,))
        user = cur.fetchone()
        if not user or not _verify_password(password, user["password_hash"]):
            raise InventoryError("Invalid username or password.")
        return {"id": user["id"], "username": user["username"]}
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def register_user(username, password):
    clean_user = (username or "").strip().lower()
    if len(clean_user) < 3 or " " in clean_user:
        raise InventoryError("Username must be at least 3 characters with no spaces.")
    if len(password or "") < 6:
        raise InventoryError("Password must be at least 6 characters.")

    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (clean_user, _hash_password(password)),
        )
        conn.commit()
        return {"id": cur.lastrowid, "username": clean_user}
    except mysql.connector.IntegrityError as err:
        conn.rollback()
        if err.errno == 1062:
            raise InventoryError("That username is already taken.") from err
        raise InventoryError(f"Could not create account: {err.msg}") from err
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def fetch_all(user_id):
    uid = int(user_id)
    conn = get_connection()
    cur = conn.cursor(dictionary=True, buffered=True)
    try:
        cur.execute("""
            SELECT s.id, s.name, s.contact_person, s.phone, s.email,
                   COUNT(i.id) AS item_count
            FROM suppliers s
            LEFT JOIN items i ON i.supplier_id = s.id AND i.user_id = %s
            WHERE s.user_id = %s
            GROUP BY s.id, s.name, s.contact_person, s.phone, s.email
            ORDER BY s.name, s.id
        """, (uid, uid))
        suppliers = cur.fetchall()

        cur.execute("""
            SELECT i.id, i.sku, i.name, i.category, i.supplier_id,
                   COALESCE(s.name, 'Unassigned') AS supplier_name,
                   i.quantity, i.reorder_level, i.unit_cost,
                   ROUND(i.quantity * i.unit_cost, 2) AS total_value,
                   CASE WHEN i.quantity <= i.reorder_level THEN 'LOW STOCK' ELSE 'OK' END AS stock_status
            FROM items i
            LEFT JOIN suppliers s ON s.id = i.supplier_id AND s.user_id = %s
            WHERE i.user_id = %s
            ORDER BY (i.quantity <= i.reorder_level) DESC, i.name, i.id
        """, (uid, uid))
        items = cur.fetchall()

        cur.execute("""
            SELECT r.id, i.sku, i.name AS item_name, r.action_type,
                   r.qty_change, r.unit_cost, r.notes,
                   DATE_FORMAT(r.logged_at, '%Y-%m-%d %H:%i') AS logged_at
            FROM restock_logs r
            JOIN items i ON i.id = r.item_id AND i.user_id = %s
            WHERE r.user_id = %s
            ORDER BY r.id DESC
            LIMIT 250
        """, (uid, uid))
        logs = cur.fetchall()

        return {"suppliers": suppliers, "items": items, "logs": logs}
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def add_supplier(user_id, name, contact_person, phone, email):
    if not name.strip():
        raise InventoryError("Supplier name is required.")
    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        cur.execute(
            "INSERT INTO suppliers (user_id, name, contact_person, phone, email) VALUES (%s, %s, %s, %s, %s)",
            (int(user_id), name.strip(), contact_person.strip(), phone.strip(), email.strip()),
        )
        conn.commit()
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def add_item(user_id, sku, name, category, supplier_id, quantity, reorder_level, unit_cost):
    uid = int(user_id)
    if not sku.strip() or not name.strip():
        raise InventoryError("SKU and item name are required.")
    if quantity < 0 or reorder_level < 0 or unit_cost < 0:
        raise InventoryError("Quantity, reorder level, and unit cost cannot be negative.")

    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        sup_id = int(supplier_id) if supplier_id else None
        if sup_id is not None:
            cur.execute("SELECT id FROM suppliers WHERE id = %s AND user_id = %s", (sup_id, uid))
            if not cur.fetchone():
                raise InventoryError("Invalid supplier for your account.")

        clean_sku = sku.strip().upper()
        cur.execute(
            """
            INSERT INTO items (user_id, sku, name, category, supplier_id, quantity, reorder_level, unit_cost)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                uid,
                clean_sku,
                name.strip(),
                category.strip() or "General",
                sup_id,
                int(quantity),
                int(reorder_level),
                float(unit_cost),
            ),
        )
        item_id = cur.lastrowid
        if int(quantity) > 0:
            cur.execute(
                """
                INSERT INTO restock_logs (user_id, item_id, action_type, qty_change, unit_cost, notes)
                VALUES (%s, %s, 'RESTOCK', %s, %s, 'Opening stock')
                """,
                (uid, item_id, int(quantity), float(unit_cost)),
            )
        conn.commit()
    except mysql.connector.IntegrityError as err:
        conn.rollback()
        if err.errno == 1062:
            raise InventoryError(f"SKU '{sku.strip().upper()}' already exists in your inventory.") from err
        raise InventoryError(f"Database integrity error: {err.msg}") from err
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def update_item(user_id, item_id, name, category, supplier_id, reorder_level, unit_cost):
    uid = int(user_id)
    iid = int(item_id)
    if not name.strip():
        raise InventoryError("Item name is required.")
    if reorder_level < 0 or unit_cost < 0:
        raise InventoryError("Reorder level and unit cost cannot be negative.")

    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        sup_id = int(supplier_id) if supplier_id else None
        if sup_id is not None:
            cur.execute("SELECT id FROM suppliers WHERE id = %s AND user_id = %s", (sup_id, uid))
            if not cur.fetchone():
                raise InventoryError("Invalid supplier for your account.")

        cur.execute(
            """
            UPDATE items
            SET name = %s, category = %s, supplier_id = %s, reorder_level = %s, unit_cost = %s
            WHERE id = %s AND user_id = %s
            """,
            (
                name.strip(),
                category.strip() or "General",
                sup_id,
                int(reorder_level),
                float(unit_cost),
                iid,
                uid,
            ),
        )
        if cur.rowcount == 0:
            raise InventoryError("Item not found in your account.")
        conn.commit()
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def log_stock_movement(user_id, item_id, action_type, qty, unit_cost, notes):
    uid = int(user_id)
    iid = int(item_id)
    if action_type not in ("RESTOCK", "STOCK_OUT"):
        raise InventoryError("Invalid action type.")
    if qty <= 0:
        raise InventoryError("Quantity must be greater than zero.")
    if unit_cost < 0:
        raise InventoryError("Unit cost cannot be negative.")

    conn = get_connection()
    cur = conn.cursor(dictionary=True, buffered=True)
    try:
        cur.execute(
            "SELECT id, quantity, unit_cost FROM items WHERE id = %s AND user_id = %s FOR UPDATE",
            (iid, uid),
        )
        item = cur.fetchone()
        if not item:
            raise InventoryError("Selected item not found in your account.")

        current_qty = int(item["quantity"])
        if action_type == "STOCK_OUT" and qty > current_qty:
            raise InventoryError(f"Insufficient stock ({current_qty} available).")

        new_qty = current_qty + qty if action_type == "RESTOCK" else current_qty - qty
        current_cost = float(item["unit_cost"])
        effective_cost = float(unit_cost) if float(unit_cost) > 0 else current_cost

        cur.execute(
            "UPDATE items SET quantity = %s, unit_cost = %s WHERE id = %s AND user_id = %s",
            (new_qty, effective_cost, iid, uid),
        )
        cur.execute(
            """
            INSERT INTO restock_logs (user_id, item_id, action_type, qty_change, unit_cost, notes)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (uid, iid, action_type, int(qty), effective_cost, notes.strip()),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()


def delete_record(user_id, table, record_id):
    if table not in {"suppliers", "items"}:
        raise InventoryError("Cannot delete this record type.")
    conn = get_connection()
    cur = conn.cursor(buffered=True)
    try:
        cur.execute(f"DELETE FROM {table} WHERE id = %s AND user_id = %s", (int(record_id), int(user_id)))
        conn.commit()
    finally:
        _drain_cursor(cur)
        cur.close()
        conn.close()