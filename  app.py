
from flask import Flask, request, redirect, render_template_string
from flask_sqlalchemy import SQLAlchemy
import string
import random

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///urls.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(2000), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)

def generate_code():
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=6))

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>URL Shortener</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial;
            background: #eef2ff;
            text-align: center;
            padding: 50px 15px;
        }
        .container {
            background: white;
            max-width: 450px;
            margin: auto;
            padding: 30px;
            border-radius: 15px;
        }
        input {
            width: 90%;
            padding: 12px;
            margin: 12px 0;
        }
        button {
            background: #4f46e5;
            color: white;
            padding: 12px 25px;
            border: none;
            border-radius: 6px;
        }
        a { color: #4f46e5; }
    </style>
</head>
<body>
<div class="container">
    <h1>URL Shortener</h1>
    <p>Convert long URLs into short links</p>
    <form method="POST">
        <input type="url" name="original_url"
        placeholder="Enter your long URL" required>
        <br>
        <button type="submit">Shorten URL</button>
    </form>
    {% if short_url %}
        <h3>Your Short URL:</h3>
        <a href="{{ short_url }}">{{ short_url }}</a>
    {% endif %}
</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    short_url = None

    if request.method == "POST":
        original_url = request.form.get("original_url", "").strip()

        if not original_url.startswith(("http://", "https://")):
            return "Invalid URL", 400

        code = generate_code()

        while URL.query.filter_by(short_code=code).first():
            code = generate_code()

        new_url = URL(
            original_url=original_url,
            short_code=code
        )

        db.session.add(new_url)
        db.session.commit()

        short_url = request.host_url + code

    return render_template_string(HTML, short_url=short_url)

@app.route("/<code>")
def redirect_url(code):
    url = URL.query.filter_by(short_code=code).first()

    if url:
        return redirect(url.original_url)

    return "URL not found", 404

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
