from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from functools import wraps
from flask import session, redirect, url_for

app = Flask(__name__)
DB_NAME = "inventory.db"


def seed_inventory():
    conn = get_db()
    cursor = conn.cursor()

    inventory_items = [
        ("PVC Pipe 2\"", "PVC", "pcs"),
        ("PVC Pipe 3\"", "PVC", "pcs"),
        ("PVC Pipe 4\"", "PVC", "pcs"),
        ("PVC WYE 4x4", "PVC", "pcs"),
        ("PVC WYE 4x3", "PVC", "pcs"),
        ("PVC WYE 4x2", "PVC", "pcs"),
        ("PVC WYE 3x2", "PVC", "pcs"),
        ("PVC WYE 2\"", "PVC", "pcs"),
        ("PVC Elbow 3\"", "PVC", "pcs"),
        ("PVC Elbow 2\"", "PVC", "pcs"),
        ("PVC Elbow 2\" 1/8 Bend", "PVC", "pcs"),
        ("PVC Tee 2\"", "PVC", "pcs"),
        ("PVC Clean Out Cover 2\"", "PVC", "pcs"),
        ("PVC Union Patente 2\"", "PVC", "pcs"),

        ("PVC Blue Pipe 1 1/4", "PVC Blue", "pcs"),
        ("PVC Blue Elbow 1 1/4", "PVC Blue", "pcs"),
        ("PVC Blue Male Adaptor 1 1/4", "PVC Blue", "pcs"),

        ("Solvent Cement", "Adhesive", "can"),
        ("Epoxy A & B", "Adhesive", "set"),

        ("GI Reducer Bushing 2 x 1 1/4", "GI", "pcs"),
        ("GI Expansion Bolt 3/8", "GI", "pcs"),
        ("GI Nut 3/8", "GI", "pcs"),
        ("GI Plug Heavy Duty 1/2", "GI", "pcs"),
        ("Full Threaded Bar", "GI", "pcs"),
        ("1/8 x 1 Flat Bar", "GI", "pcs"),

        ("Red Oxide Paint Quart", "Paint", "can"),
        ("Paint Brush 2\"", "Paint", "pcs"),

        ("Gate Valve Kitz Brand 1\"", "Valve", "pcs"),
        ("Gate Valve Kitz Brand 1/2\"", "Valve", "pcs"),

        ("PPR Pipe 20mm PN20", "PPR", "pcs"),
        ("PPR Pipe 25mm PN20", "PPR", "pcs"),
        ("PPR Pipe 32mm PN20", "PPR", "pcs"),
        ("PPR Elbow 20mm", "PPR", "pcs"),
        ("PPR Elbow 25mm", "PPR", "pcs"),
        ("PPR Elbow 32mm", "PPR", "pcs"),
        ("PPR Tee 32mm", "PPR", "pcs"),
        ("PPR Threaded Tee 20mm", "PPR", "pcs"),
        ("PPR Endcap 20mm", "PPR", "pcs"),
        ("PPR Male Adaptor 20mm", "PPR", "pcs"),
        ("PPR Male Adaptor 32mm", "PPR", "pcs"),
        ("PPR Coupling 20mm", "PPR", "pcs"),
        ("PPR Coupling 25mm", "PPR", "pcs"),
        ("PPR Coupling 32mm", "PPR", "pcs"),
        ("PPR Equal Tee 1/2\"", "PPR", "pcs"),
        ("PPR Coupling Reducer 32x25", "PPR", "pcs"),
        ("PPR Coupling Reducer 25x20", "PPR", "pcs"),
        ("PPR Coupling Reducer 32x20", "PPR", "pcs"),
    ]

    for item in inventory_items:
        name = item[0]
        cursor.execute("""
            INSERT OR IGNORE INTO items (name, qty, min_qty)
            VALUES (?, 0, 0)
        """, (name,))

    conn.commit()
    conn.close()







# ---------- DATABASE ----------
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function




def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        qty INTEGER NOT NULL,
        min_qty INTEGER NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_id INTEGER,
        quantity INTEGER,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        date TEXT NOT NULL,
        FOREIGN KEY (item_id) REFERENCES items(id)
)
""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT,
        contact TEXT
    )
    """)
    conn.commit()
    conn.close()


init_db()



# ---------- ROUTES ----------

@app.route("/")
def splash():
    return render_template("splash.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["secret_key"] == "OWNER123":
            return redirect("/dashboard")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    conn = get_db()
    return render_template("dashboard.html")
    total_items = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    low_stock = conn.execute(
        "SELECT COUNT(*) FROM items WHERE qty <= min_qty"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_items=total_items,
        low_stock=low_stock
    )


@app.route("/inventory", methods=["GET", "POST"])
def inventory():
    conn = get_db()

    # ADD ITEM (MANUAL ENTRY)
    if request.method == "POST":
        name = request.form["name"]
        qty = request.form["qty"]
        min_qty = request.form["min_qty"]

        conn.execute("""
            INSERT OR IGNORE INTO items (name, qty, min_qty)
            VALUES (?, ?, ?)
        """, (name, qty, min_qty))
        conn.commit()

    # FETCH ALL ITEMS (SEEDED + MANUAL)
    items = conn.execute("""
        SELECT id, name, qty, min_qty
        FROM items
        ORDER BY name ASC
    """).fetchall()

    conn.close()
    return render_template("inventory.html", items=items)




@app.route("/reports")
def reports():
    return render_template("reports.html")

@app.route("/suppliers", methods=["GET", "POST"])
def suppliers():
    conn = get_db()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        contact = request.form["contact"]

        conn.execute(
            "INSERT INTO suppliers (name, email, contact) VALUES (?, ?, ?)",
            (name, email, contact)
        )
        conn.commit()

    suppliers = conn.execute("SELECT * FROM suppliers").fetchall()
    conn.close()

    return render_template("suppliers.html", suppliers=suppliers)




@app.route("/purchases", methods=["GET", "POST"])
def purchases():
    conn = get_db()
    cursor = conn.cursor()

    # Handle form submission
    if request.method == "POST":
        item_id = request.form.get("item_id")
        quantity = request.form.get("quantity")

        if item_id and quantity:
            cursor.execute("""
                INSERT INTO purchases (item_id, quantity, date)
                VALUES (?, ?, DATE('now'))
            """, (item_id, quantity))

            # Update inventory quantity
            cursor.execute("""
                UPDATE items
                SET qty = qty + ?
                WHERE id = ?
            """, (quantity, item_id))

            conn.commit()

    # Always load items for dropdown
    items = cursor.execute("SELECT id, name FROM items").fetchall()

    # Load purchase history
    purchase_list = cursor.execute("""
        SELECT p.id, i.name, p.quantity, p.date
        FROM purchases p
        JOIN items i ON p.item_id = i.id
        ORDER BY p.date DESC
    """).fetchall()

    conn.close()

    return render_template(
        "purchases.html",
        items=items,
        purchases=purchase_list
    )


# =========================
# PLACEHOLDER ROUTES
# =========================




@app.route("/logout")
def logout():
    return redirect(url_for("login"))


    return render_template(
        "purchases.html",
        items=items,
        history=history
    )


if __name__ == "__main__":
    seed_inventory()
    app.run(debug=True)
