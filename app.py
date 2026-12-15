import secrets
import sqlite3
import string
from urllib.parse import urlparse

from flask import Flask, abort, g, jsonify, redirect, render_template, request

app = Flask(__name__)
DB_PATH = "urls.db"
ALPHABET = string.ascii_letters + string.digits
CODE_LENGTH = 6


# ---------- Database ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS urls (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   code TEXT UNIQUE NOT NULL,
                   original_url TEXT NOT NULL,
                   clicks INTEGER NOT NULL DEFAULT 0,
                   created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
               )"""
        )


# ---------- Helpers ----------
def is_valid_url(value):
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def generate_code():
    db = get_db()
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        if not db.execute("SELECT 1 FROM urls WHERE code = ?", (code,)).fetchone():
            return code


def row_to_dict(row):
    return {
        "code": row["code"],
        "short_url": request.host_url + row["code"],
        "original_url": row["original_url"],
        "clicks": row["clicks"],
        "created_at": row["created_at"],
    }


# ---------- Pages ----------
@app.route("/")
def index():
    return render_template("index.html")


# ---------- API ----------
@app.route("/api/shorten", methods=["POST"])
def shorten():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    custom = (data.get("custom") or "").strip()

    if not url:
        return jsonify(error="Please enter a URL."), 400
    if not is_valid_url(url):
        return jsonify(error="Enter a full URL starting with http:// or https://"), 400

    db = get_db()
    if custom:
        if not (3 <= len(custom) <= 20) or not all(c in ALPHABET + "-_" for c in custom):
            return jsonify(error="Custom code: 3-20 letters, numbers, - or _"), 400
        if custom in ("api", "static") or db.execute(
            "SELECT 1 FROM urls WHERE code = ?", (custom,)
        ).fetchone():
            return jsonify(error="That custom code is already taken."), 409
        code = custom
    else:
        code = generate_code()

    db.execute("INSERT INTO urls (code, original_url) VALUES (?, ?)", (code, url))
    db.commit()
    row = db.execute("SELECT * FROM urls WHERE code = ?", (code,)).fetchone()
    return jsonify(row_to_dict(row)), 201


@app.route("/api/urls")
def list_urls():
    rows = get_db().execute("SELECT * FROM urls ORDER BY id DESC LIMIT 20").fetchall()
    return jsonify([row_to_dict(r) for r in rows])


@app.route("/api/urls/<code>", methods=["DELETE"])
def delete_url(code):
    db = get_db()
    cur = db.execute("DELETE FROM urls WHERE code = ?", (code,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="Not found."), 404
    return jsonify(deleted=code)


# ---------- Redirect ----------
@app.route("/<code>")
def follow(code):
    db = get_db()
    row = db.execute("SELECT * FROM urls WHERE code = ?", (code,)).fetchone()
    if row is None:
        abort(404)
    db.execute("UPDATE urls SET clicks = clicks + 1 WHERE code = ?", (code,))
    db.commit()
    return redirect(row["original_url"], code=302)


@app.errorhandler(404)
def not_found(_e):
    if request.path.startswith("/api/"):
        return jsonify(error="Not found."), 404
    return "<h2>Link not found</h2><p><a href='/'>Create a short link</a></p>", 404


init_db()

if __name__ == "__main__":
    app.run(debug=True)
