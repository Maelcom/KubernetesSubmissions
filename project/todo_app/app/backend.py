import atexit
import logging
import os

from flask import Flask, jsonify, redirect, request
from psycopg.rows import scalar_row
from psycopg_pool import ConnectionPool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PORT = int(os.getenv("PORT") or "8000")
app = Flask(__name__)

DB_URL = os.environ["DATABASE_URL"]
pool = ConnectionPool(conninfo=DB_URL, min_size=1, max_size=5)
atexit.register(pool.close)


def init_db():
    with pool.connection() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                text VARCHAR(140) NOT NULL DEFAULT '',
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
        """)
        return


def get_todos() -> list[str]:
    with pool.connection() as conn, conn.cursor(row_factory=scalar_row) as cur:
        cur.execute("SELECT text FROM todos;")
        return cur.fetchall()


def add_todo(text):
    max_len = 140
    text = text.strip()

    if len(text) > max_len:
        logger.error(f"Rejected todo (too long {len(text)}>{max_len}): {text}")
        return

    logger.info(f"Created todo: {text}")

    with pool.connection() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO todos (text) VALUES (%s);", (text,))
        return


@app.get("/todos")
def get_todos_list():
    return jsonify(get_todos())


@app.post("/todos")
def create_todo():
    text = request.form.get("todo-input", "").strip()
    if text:
        add_todo(text)
    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=PORT)
