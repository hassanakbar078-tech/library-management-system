import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "library.db")

conn = sqlite3.connect(DB_NAME)
with open(os.path.join(BASE_DIR, "schema.sql")) as f:
    conn.executescript(f.read())
conn.close()
print("Database created.")
