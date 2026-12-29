import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import check_password_hash
from db import get_conn, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-lab-secret")

init_db()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        with get_conn() as conn:
            user = conn.execute(
                "SELECT id, username, password_hash, role FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        error = "Invalid credentials."
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    with get_conn() as conn:
        invoices = conn.execute(
            "SELECT id, item, amount, status FROM invoices WHERE user_id = ?",
            (session["user_id"],),
        ).fetchall()
    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"],
        invoices=invoices,
    )

@app.route("/api/invoices/<int:invoice_id>")
@login_required
def get_invoice(invoice_id):
    with get_conn() as conn:
        inv = conn.execute(
            "SELECT id, user_id, item, amount, status FROM invoices WHERE id = ?",
            (invoice_id,),
        ).fetchone()
    if not inv:
        return jsonify({"error": "Not found"}), 404
    if inv["user_id"] != session["user_id"] and session.get("role") != "staff":
        return jsonify({"error": "Forbidden"}), 403
    return jsonify(dict(inv))

@app.route("/admin")
@login_required
def admin():
    if session.get("role") != "staff":
        return "Forbidden", 403
    with get_conn() as conn:
        users = conn.execute("SELECT id, username, role FROM users").fetchall()
    return render_template("admin.html", users=users)