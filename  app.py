

from flask import Flask, request, redirect, render_template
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


@app.route("/", methods=["GET", "POST"])
def home():
    short_url = None
    error = None

    if request.method == "POST":
        original_url = request.form.get("original_url", "").strip()

        if not original_url.startswith(("http://", "https://")):
            error = "Please enter a valid URL."
        else:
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

    return render_template(
        "index.html",
        short_url=short_url,
        error=error
    )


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
