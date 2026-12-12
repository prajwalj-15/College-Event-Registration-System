from typing import Optional
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy.exc import IntegrityError
from app.models import Event, User, db
from app.utils import is_valid_email, validate_student_registration

auth_bp = Blueprint("auth", __name__)


def _resolve_pending_event() -> Optional[Event]:
    raw_id = request.values.get("event_id", "").strip()
    if not raw_id.isdigit():
        return None
    return db.session.get(Event, int(raw_id))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.current_user:
        return redirect(
            url_for("admin.dashboard" if g.current_user.role == "admin" else "student.dashboard")
        )

    pending_event = _resolve_pending_event()

    if request.method == "POST":
        errors, cleaned = validate_student_registration(request.form)
        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("auth/register.html", pending_event=pending_event), 400

        if User.query.filter_by(email=cleaned["email"]).first():
            flash("An account with this college email already exists.", "danger")
            return render_template("auth/register.html", pending_event=pending_event), 409

        if User.query.filter_by(student_roll=cleaned["student_roll"]).first():
            flash("This Student Roll / USN is already registered.", "danger")
            return render_template("auth/register.html", pending_event=pending_event), 409

        student = User(
            full_name=cleaned["full_name"],
            student_roll=cleaned["student_roll"],
            department=cleaned["department"],
            email=cleaned["email"],
            role="student",
        )
        student.set_password(cleaned["password"])

        try:
            db.session.add(student)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Registration failed due to duplicate student details.", "danger")
            return render_template("auth/register.html", pending_event=pending_event), 409

        flash("Student account created successfully! Please sign in.", "success")
        if pending_event:
            return redirect(url_for("auth.login", event_id=pending_event.id))
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", pending_event=pending_event)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.current_user:
        return redirect(
            url_for("admin.dashboard" if g.current_user.role == "admin" else "student.dashboard")
        )

    pending_event = _resolve_pending_event()

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not is_valid_email(email) or not password:
            flash("Please provide both a valid email and password.", "danger")
            return render_template("auth/login.html", pending_event=pending_event), 400

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", pending_event=pending_event), 401

        if user.role != "student":
            flash("Please use the dedicated Admin Portal to sign in as an administrator.", "warning")
            return redirect(url_for("auth.admin_login"))

        session.clear()
        session.permanent = True
        session["user_id"] = user.id
        session["user_role"] = user.role
        flash(f"Welcome back, {user.full_name}!", "success")

        if pending_event:
            flash(
                f"Please answer the quick questions below to complete your registration for '{pending_event.title}'.",
                "info",
            )
            return redirect(url_for("student.register_event_page", event_id=pending_event.id))

        return redirect(url_for("student.dashboard"))

    return render_template("auth/login.html", pending_event=pending_event)


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if g.current_user:
        return redirect(
            url_for("admin.dashboard" if g.current_user.role == "admin" else "student.dashboard")
        )

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not is_valid_email(email) or not password:
            flash("Please provide valid administrator credentials.", "danger")
            return render_template("auth/admin_login.html"), 400

        user = User.query.filter_by(email=email, role="admin").first()
        if not user or not user.check_password(password):
            flash("Invalid administrator email or password.", "danger")
            return render_template("auth/admin_login.html"), 401

        session.clear()
        session.permanent = True
        session["user_id"] = user.id
        session["user_role"] = user.role
        flash(f"Signed in as Administrator ({user.full_name}).", "success")
        return redirect(url_for("admin.dashboard"))

    return render_template("auth/admin_login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("main.index"))
