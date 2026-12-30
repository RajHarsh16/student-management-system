"""Local Flask prototype based on the student management project report."""
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from jinja2 import DictLoader
from ui import TEMPLATES

from flask import Flask, redirect, render_template, request, session, url_for, abort
from werkzeug.security import check_password_hash, generate_password_hash


def create_app(database=None, secret_key=None):
    app = Flask(__name__)
    app.jinja_loader = DictLoader(TEMPLATES)
    app.config.update(
        SECRET_KEY=secret_key or os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
        DATABASE=str(database or Path(app.instance_path) / "students.sqlite3"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    @contextmanager
    def get_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL
        )""")

    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        return session["csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            expected = session.get("csrf_token", "")
            supplied = request.form.get("csrf_token", "")
            if not expected or not secrets.compare_digest(expected, supplied):
                abort(400)

    @app.get("/")
    def home():
        return render_template("home.html")

    @app.post("/register")
    def register():
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or "@" not in email or len(password) < 8:
            return render_template("home.html", error="Enter a name, valid email and password of at least 8 characters."), 400
        try:
            with get_db() as db:
                db.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                           (name, email, generate_password_hash(password)))
        except sqlite3.IntegrityError:
            return render_template("home.html", error="An account with that email already exists."), 409
        return redirect(url_for("home"))

    @app.post("/login")
    def login():
        email = request.form.get("email", "").strip().lower()
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user is None or not check_password_hash(user["password_hash"], request.form.get("password", "")):
            return render_template("home.html", error="Invalid email or password."), 401
        session.clear()
        session["user_id"] = user["id"]
        session["name"] = user["name"]
        return redirect(url_for("dashboard"))

    @app.get("/dashboard")
    def dashboard():
        if "user_id" not in session:
            return redirect(url_for("home"))
        return render_template("dashboard.html", name=session["name"])

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("home"))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
