from db import query

CURRENT_USER = None

#user registration: create
def register():
    print("\n=== Register ===")
    username = input("Username: ").strip()
    if not username:
        print("Username required."); return
    existing = query("SELECT user_id FROM users WHERE username=%s", (username,))
    if existing:
        print("Username already taken."); return
    password = input("Password: ").strip()
    full_name = input("Full name: ").strip()
    phone = input("Phone: ").strip()
    query(
        "INSERT INTO users (username, password, full_name, phone) VALUES (%s,%s,%s,%s)",
        (username, password, full_name, phone),
        fetch=False,
    )
    print("Registered! You can now log in.")

#user login
def login():
    global CURRENT_USER
    print("\n=== Login ===")
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    rows = query("SELECT * FROM users WHERE username=%s", (username,))
    if not rows or rows[0]["password"] != password:
        print("Invalid credentials."); return
    CURRENT_USER = rows[0]
    print(f"Welcome, {CURRENT_USER['full_name']}!")

#view products: read
def view_products():
    rows = query(
        "SELECT product_id, name, size, price, stock FROM products ORDER BY product_id"
    )
    print("\n=== Products ===")
    print(f"{'ID':<4}{'Name':<25}{'Size':<6}{'Price':<10}{'Stock':<6}")
    for r in rows:
        print(f"{r['product_id']:<4}{r['name']:<25}{r['size'] or '-':<6}"
              f"${r['price']:<9}{r['stock']:<6}")
    return rows

#place order: create
def place_order():
    products = view_products()
    if not products:
        return
    try:
        pid = int(input("Enter product ID to order: "))
        qty = int(input("Quantity: "))
    except ValueError:
        print("Invalid number."); return
    if qty <= 0:
        print("Quantity must be > 0."); return

    rows = query("SELECT stock FROM products WHERE product_id=%s", (pid,))
    if not rows:
        print("Product not found."); return
    if rows[0]["stock"] < qty:
        print(f"Not enough stock. Available: {rows[0]['stock']}")
        return

    from db import get_connection
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE products SET stock = stock - %s WHERE product_id=%s AND stock >= %s",
            (qty, pid, qty),
        )
        if cur.rowcount == 0:
            print("Could not reserve stock (concurrent update)."); conn.rollback(); return
        cur.execute(
            "INSERT INTO orders (user_id, product_id, quantity, status) "
            "VALUES (%s,%s,%s,'PLACED')",
            (CURRENT_USER["user_id"], pid, qty),
        )
        conn.commit()
        print(f"Order placed! Order ID: {cur.lastrowid}")
    except Exception as e:
        conn.rollback()
        print("Order failed:", e)
    finally:
        cur.close(); conn.close()

#view orders: read
def view_orders():
    rows = query(
        """SELECT o.order_id, p.name, o.quantity, p.price,
                  (o.quantity * p.price) AS subtotal, o.order_date
           FROM orders o JOIN products p ON p.product_id = o.product_id
           WHERE o.user_id = %s
           ORDER BY o.order_date DESC""",
        (CURRENT_USER["user_id"],),
    )
    print("\n=== Your Orders ===")
    if not rows:
        print("No orders yet."); return []
    print(f"{'ID':<4}{'Product':<25}{'Qty':<5}{'Price':<10}{'Subtotal':<12}{'Date'}")
    for r in rows:
        print(f"{r['order_id']:<4}{r['name']:<25}{r['quantity']:<5}"
              f"${r['price']:<9}${r['subtotal']:<11}"
              f"{r['order_date'].strftime('%Y-%m-%d %H:%M')}")
    return rows

#cancel order: delete
def cancel_order():
    orders = view_orders()
    if not orders:
        print("No orders to cancel."); return
    try:
        oid = int(input("Enter order ID to cancel (0 to go back): "))
    except ValueError:
        print("Invalid number."); return
    if oid == 0:
        return

    target = next((o for o in orders if o["order_id"] == oid), None)
    if not target:
        print("Order not found or not yours."); return

    from db import get_connection
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT product_id, quantity FROM orders "
            "WHERE order_id=%s AND user_id=%s",
            (oid, CURRENT_USER["user_id"]),
        )
        row = cur.fetchone()
        if not row:
            print("Cannot cancel this order."); conn.rollback(); return
        product_id, qty = row

        cur.execute("UPDATE products SET stock = stock + %s WHERE product_id=%s",
                    (qty, product_id))
        cur.execute("DELETE FROM orders WHERE order_id=%s", (oid,))
        conn.commit()
        print(f"Order {oid} cancelled and deleted; stock restored.")
    except Exception as e:
        conn.rollback()
        print("Cancel failed:", e)
    finally:
        cur.close(); conn.close()

#update profile: update
def update_profile():
    global CURRENT_USER
    print(f"\nCurrent: {CURRENT_USER['full_name']} | {CURRENT_USER['phone']}")
    name = input("New full name (blank to keep): ").strip()
    phone = input("New phone (blank to keep): ").strip()

    updates, params = [], []
    if name:
        updates.append("full_name=%s"); params.append(name)
    if phone:
        updates.append("phone=%s"); params.append(phone)
    if not updates:
        print("Nothing to update."); return

    params.append(CURRENT_USER["user_id"])
    query(f"UPDATE users SET {', '.join(updates)} WHERE user_id=%s",
          tuple(params), fetch=False)

    rows = query("SELECT * FROM users WHERE user_id=%s", (CURRENT_USER["user_id"],))
    CURRENT_USER = rows[0]
    print("Profile updated.")

#customer menu
def customer_menu():
    global CURRENT_USER
    while True:
        print("\n--- Customer Menu ---")
        print("1. View products")
        print("2. Place an order")
        print("3. View my orders (and cancel)")
        print("4. Update my information")
        print("5. Log out")
        choice = input("Choose: ").strip()
        if choice == "1":   view_products()
        elif choice == "2": place_order()
        elif choice == "3":
            view_orders()
            if input("Cancel an order? (y/N): ").lower() == "y":
                cancel_order()
        elif choice == "4": update_profile()
        elif choice == "5":
            CURRENT_USER = None
            print("Logged out."); return
        else:
            print("Invalid choice.")

def main():
    while True:
        print("\n=== Welcome to SELECT * Apparel ===")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            login()
            if CURRENT_USER:
                customer_menu()
        elif choice == "2":
            register()
        elif choice == "3":
            print("Goodbye!"); break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
