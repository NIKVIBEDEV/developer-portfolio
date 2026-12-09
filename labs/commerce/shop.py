"""Local, in-memory ecommerce checkout reference. No payment or personal data."""
import sqlite3
import json
import threading
import uuid

PRODUCTS = [
    {"id": "desk", "name": "Desk lamp", "price": 129900, "stock": 8, "category": "Workspace"},
    {"id": "case", "name": "Travel case", "price": 79900, "stock": 12, "category": "Accessories"},
    {"id": "stand", "name": "Laptop stand", "price": 199900, "stock": 6, "category": "Workspace"},
    {"id": "notebook", "name": "Notebook", "price": 34900, "stock": 20, "category": "Essentials"},
]

class CheckoutError(ValueError):
    pass

class Shop:
    def __init__(self):
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.lock = threading.Lock()
        self.db.executescript("""
        CREATE TABLE product(id TEXT PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL CHECK(price >= 0), stock INTEGER NOT NULL CHECK(stock >= 0), category TEXT NOT NULL);
        CREATE TABLE orders(key TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, receipt TEXT NOT NULL);
        """)
        self.db.executemany("INSERT INTO product VALUES (:id,:name,:price,:stock,:category)", PRODUCTS)
        self.db.commit()

    def catalog(self):
        with self.lock:
            return [dict(zip(("id","name","price","stock","category"),row)) for row in self.db.execute("SELECT * FROM product ORDER BY id")]

    def checkout(self, items, key):
        if not isinstance(key, str) or not 8 <= len(key) <= 100 or not isinstance(items, dict) or not 1 <= len(items) <= 20:
            raise CheckoutError("Invalid order")
        if any(not isinstance(pid, str) or type(qty) is not int or not 1 <= qty <= 99 for pid,qty in items.items()):
            raise CheckoutError("Invalid quantity")
        fingerprint = json.dumps(items, sort_keys=True)
        with self.lock, self.db:
            existing = self.db.execute("SELECT fingerprint, receipt FROM orders WHERE key=?", (key,)).fetchone()
            if existing:
                if existing[0] != fingerprint:
                    raise CheckoutError("Idempotency key already used")
                return json.loads(existing[1])
            total, lines = 0, []
            for pid,qty in sorted(items.items()):
                row = self.db.execute("SELECT name,price,stock FROM product WHERE id=?", (pid,)).fetchone()
                if not row or row[2] < qty:
                    raise CheckoutError("Product unavailable or insufficient stock")
                name,price,_ = row
                self.db.execute("UPDATE product SET stock=stock-? WHERE id=?", (qty,pid))
                total += price * qty
                lines.append({"name":name,"quantity":qty,"unit_price":price})
            receipt = {"id":str(uuid.uuid4()),"total":total,"currency":"INR","lines":lines,"status":"demo_order"}
            self.db.execute("INSERT INTO orders VALUES (?,?,?)", (key,fingerprint,json.dumps(receipt)))
            return receipt
