import atexit
import logging
import os

from flask import Flask
from psycopg.rows import scalar_row
from psycopg_pool import ConnectionPool

logger = logging.getLogger(__name__)

PORT = int(os.getenv("PORT") or "8002")
app = Flask(__name__)

DB_URL = os.environ["DATABASE_URL"]
pool = ConnectionPool(conninfo=DB_URL, min_size=1, max_size=5)
atexit.register(pool.close)


def init_db():
    with pool.connection() as conn, conn.cursor(row_factory=scalar_row) as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS count (count INT NOT NULL DEFAULT 0);")
        cur.execute("SELECT COUNT(*) FROM count;")
        exists = cur.fetchone()
        if not exists:
            cur.execute("INSERT INTO count (count) VALUES (0);")
        return


def get_counter():
    with pool.connection() as conn, conn.cursor(row_factory=scalar_row) as cur:
        cur.execute("SELECT count FROM count;")
        return cur.fetchone()


def increment_counter():
    with pool.connection() as conn, conn.cursor(row_factory=scalar_row) as cur:
        cur.execute("UPDATE count SET count = count + 1 RETURNING count;")
        return cur.fetchone()


@app.get("/pingpong")
def count():
    return f"pong {increment_counter()}"


@app.get("/pings")
def get_pings():
    return f"{get_counter()}"


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=PORT)
