"""Creates the PostgreSQL database (pmis_db) if it does not exist yet. Used by start_postgres.bat."""
import os
import sys
from urllib.parse import urlparse

import psycopg2

url = urlparse(os.environ["DATABASE_URL"])
name = url.path.lstrip("/")
try:
    conn = psycopg2.connect(host=url.hostname, port=url.port or 5432, user=url.username,
                            password=url.password, dbname="postgres")
except psycopg2.OperationalError as e:
    print("\nCould not connect to PostgreSQL.")
    print("- Is PostgreSQL installed and running?")
    print("- Did you type the correct password?")
    print("Details:", e)
    sys.exit(1)

conn.autocommit = True
cur = conn.cursor()
cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
if cur.fetchone():
    print(f"Database '{name}' found.")
else:
    cur.execute(f'CREATE DATABASE "{name}"')
    print(f"Database '{name}' created.")
conn.close()
