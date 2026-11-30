import logging
import os

import requests
from flask import Flask, Response

PORT = int(os.getenv("PORT") or "8001")
LOG_FILE = os.getenv("LOG_FILE", "log.txt")
PONG_COUNT_URL = os.getenv("PONG_COUNT_URL", "")
INFO_FILE = os.getenv("INFO_FILE", "info.txt")
MESSAGE = os.getenv("MESSAGE", "")
logger = logging.getLogger(__name__)
app = Flask(__name__)


@app.get("/")
def home():
    pong_count = None
    try:
        pong_count = requests.get(PONG_COUNT_URL, timeout=2).text
    except requests.RequestException:
        logger.exception("failed to get pong count")

    env_var_text = f"env variable: {MESSAGE}"
    pongs_text = f"Ping / Pongs: {pong_count}"

    with open(INFO_FILE, "r") as info:
        info_file_content = f"file content: {info.read().strip()}"
    with open(LOG_FILE, "r") as log:
        log_file_content = f"{log.read().strip()}"

    resp = f"{info_file_content}\n{env_var_text}\n{log_file_content}\n{pongs_text}"

    return Response(resp, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
