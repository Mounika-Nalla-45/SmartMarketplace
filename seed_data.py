import random
from datetime import UTC, datetime, timedelta

ADJECTIVES = ["Lightweight", "Powerful", "Compact", "Wireless", "Portable", "Premium", "Budget"]
PRODUCTS = [
    ("Laptop", "Electronics/Computers", "for programming study and everyday productivity"),
    ("Gaming Laptop", "Electronics/Computers", "with graphics performance and fast processing"),
    ("Headphones", "Electronics/Audio", "with clear sound and comfortable fit"),
    ("Smartphone", "Electronics/Mobile", "with long battery life and a sharp camera"),
    ("Keyboard", "Electronics/Accessories", "with responsive keys for work"),
    ("Running Shoes", "Fashion/Footwear", "comfortable shoes for daily running"),
    ("Backpack", "Fashion/Bags", "durable bag for college and travel"),
    ("Monitor", "Electronics/Computers", "high resolution display for productivity"),
    ("Tablet", "Electronics/Mobile", "portable device for reading and notes"),
    ("Desk Lamp", "Home/Lighting", "energy efficient light for study desks"),
]
def seed_database(con):
    random.seed(42)
    rows=[]
    for i in range(1,1001):
        kind, category, desc = random.choice(PRODUCTS)
        title=f"{random.choice(ADJECTIVES)} {kind} Model {i:04d}"
        PRICE_RANGES = {
        "Laptop": (35999, 89999),
        "Gaming Laptop": (59999, 179999),
        "Headphones": (799, 14999),
        "Smartphone": (6999, 79999),
        "Keyboard": (499, 6999),
        "Running Shoes": (899, 7999),
        "Backpack": (599, 4999),
        "Monitor": (6999, 34999),
        "Tablet": (7999, 64999),
        "Desk Lamp": (399, 3999),}
        min_price, max_price = PRICE_RANGES[kind]
        price = random.randint(min_price, max_price)
        stock=random.randint(0, 80)
        rows.append((i,title,f"{title} {desc}. Suitable for home, office and students.",
                     category,price,stock,1))
    con.executemany("""INSERT INTO products(id,title,description,category,price,stock,version)
                       VALUES(?,?,?,?,?,?,?)""", rows)
    now=datetime.now(UTC)
    events=[]
    for _ in range(1800):
        p=random.randint(1,1000)
        typ=random.choices(["search","view","purchase"],[0.25,0.65,0.10])[0]
        when=now-timedelta(minutes=random.randint(0,60*24*14))
        events.append((p,typ,f"user_{random.randint(1,280):04d}",when.isoformat()))
    con.executemany("""INSERT INTO events(product_id,event_type,anonymous_user_id,occurred_at)
                       VALUES(?,?,?,?)""", events)

def update_existing_product_prices(con):
    """Update prices of existing seeded products and preserve price history."""

    price_ranges = {
        "Gaming Laptop": (59999, 179999),
        "Laptop": (35999, 89999),
        "Headphones": (799, 14999),
        "Smartphone": (6999, 79999),
        "Keyboard": (499, 6999),
        "Running Shoes": (899, 7999),
        "Backpack": (599, 4999),
        "Monitor": (6999, 34999),
        "Tablet": (7999, 64999),
        "Desk Lamp": (399, 3999),
    }

    products = con.execute(
        "SELECT * FROM products WHERE id BETWEEN 1 AND 1000"
    ).fetchall()

    updated = 0

    for product in products:
        title = product["title"]

        product_type = next(
            (kind for kind in price_ranges if kind in title),
            None
        )

        if product_type is None:
            continue

        min_price, max_price = price_ranges[product_type]

        # Generate a reproducible price for each product.
        rng = random.Random(42 + product["id"])
        new_price = rng.randint(min_price, max_price)

        if product["price"] == new_price:
            continue

        # Preserve the previous product version.
        con.execute(
            """
            INSERT INTO product_history
            (product_id, title, description, category, price, stock, version)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                product["id"],
                product["title"],
                product["description"],
                product["category"],
                product["price"],
                product["stock"],
                product["version"],
            ),
        )

        con.execute(
            """
            UPDATE products
            SET price = ?, version = version + 1,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (new_price, product["id"]),
        )

        updated += 1

    return updated

