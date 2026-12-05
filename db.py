from typing import List
import csv
import sqlite3
from sqlite3 import Connection
from dataclasses import dataclass


connection = sqlite3.connect("radar.db")
# SQLite ignora las foreign keys si no se activan en cada conexión.
connection.execute("PRAGMA foreign_keys = ON")

connection.execute("""
    CREATE TABLE IF NOT EXISTS product (
        id INTEGER PRIMARY KEY,
        name TEXT,
        description TEXT,
        comments INTEGER,
        stars INTEGER
    )
""")

connection.execute("""
    CREATE TABLE IF NOT EXISTS price (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL REFERENCES product(id),
        price_mxn REAL,
        price_usd REAL,
        modified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
""")

@dataclass
class Product:
    name: str
    description: str
    comments: int = 0
    stars: int = 0

def get_all_products_from_csv(csv_file_name: str) -> List[Product]:
    with open(csv_file_name, encoding="utf-8") as file:
        return [
            Product(name=line["nombre"], description=line["descripcion"])
            for line in csv.DictReader(file)
        ]


def insert_products_to_product_table(conn: Connection, products: List[Product]) -> None:
    for index, product in enumerate(products):
        conn.execute("INSERT OR IGNORE INTO product VALUES (?, ?, ?, ?, ?)", 
        (index, product.name, product.description, product.comments, product.stars)
        )
    conn.commit()

if __name__ == "__main__":
    products = get_all_products_from_csv("laptops.csv")
    insert_products_to_product_table(conn=connection, products=products)
