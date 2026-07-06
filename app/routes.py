from werkzeug.security import generate_password_hash, check_password_hash
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
import psycopg2

from .db import get_conn, init_db
from .auth import login_required


bp = Blueprint("routes", __name__)


@bp.get("/health")
def health():
    return {"ok": True}


@bp.get("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("routes.dashboard"))
    return redirect(url_for("routes.login"))


@bp.route("/init-db", methods=["POST"])
def init_db_route():
    init_db()
    return {"ok": True, "message": "DB initialized"}


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = (request.form.get("username") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    if not username or not email or not password:
        flash("All fields are required.", "danger")
        return render_template("register.html"), 400

    password_hash = generate_password_hash(password)

    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO users (username, email, password_hash)
                    VALUES (%s, %s, %s)
                    RETURNING id
                    """,
                    (username, email, password_hash),
                )
                user_id = cur.fetchone()[0]
        session["user_id"] = user_id
        session["username"] = username
        flash("Account created. You are now logged in.", "success")
        return redirect(url_for("routes.dashboard"))
    except psycopg2.errors.UniqueViolation:
        flash("Username or email already exists.", "danger")
        return render_template("register.html"), 409
    finally:
        conn.close()


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    if not email or not password:
        flash("Email and password are required.", "danger")
        return render_template("login.html"), 400

    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, username, password_hash
                FROM users
                WHERE email = %s
                """,
                (email,),
            )
            row = cur.fetchone()
            if not row:
                flash("Invalid email or password.", "danger")
                return render_template("login.html"), 401

            user_id, username, password_hash = row
            if not check_password_hash(password_hash, password):
                flash("Invalid email or password.", "danger")
                return render_template("login.html"), 401

        session["user_id"] = user_id
        session["username"] = username
        flash("Logged in successfully.", "success")
        return redirect(url_for("routes.dashboard"))
    finally:
        conn.close()


@bp.post("/logout")
def logout():
    session.clear()
    flash("You are now logged out.", "info")
    return redirect(url_for("routes.login"))


@bp.get("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=session.get("username"))

