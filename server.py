import os

from flask import Flask, render_template

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")


def load_env_file(path):
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


load_env_file(ENV_PATH)

WEB_HOST = os.getenv("WEB_HOST", "0.0.0.0").strip() or "0.0.0.0"
WEB_PORT = int(os.getenv("WEB_PORT", "5003"))
ROBOT_SIGNALING_URL = os.getenv("ROBOT_SIGNALING_URL", "ws://127.0.0.1:5002").strip() or "ws://127.0.0.1:5002"


@app.get("/")
def home():
    return render_template("index.html", signaling_url=ROBOT_SIGNALING_URL)


@app.get("/camera")
def camera():
    return render_template("camera.html", signaling_url=ROBOT_SIGNALING_URL)


if __name__ == "__main__":
    app.run(debug=True, host=WEB_HOST, port=WEB_PORT)
