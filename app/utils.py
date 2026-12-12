import json
import re
from datetime import datetime
from functools import wraps
from typing import Dict, List, Optional, Tuple
from flask import flash, g, redirect, session, url_for
from sqlalchemy.exc import IntegrityError
from app.models import Event, Registration, db

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
ALLOWED_CATEGORIES = {"Technology", "Hackathon", "Workshop", "Cultural", "Career", "Sports"}
ALLOWED_IMAGE_PREFIXES = ("images/", "http://", "https://", "/")


def is_valid_email(email: str) -> bool:
    return bool(email and EMAIL_REGEX.match(email.strip()))


def validate_student_registration(form: Dict[str, str]) -> Tuple[List[str], Dict[str, str]]:
    """Validate and normalize student sign-up fields."""
    errors: List[str] = []
    full_name = form.get("full_name", "").strip()
    student_roll = form.get("student_roll", "").strip().upper()
    department = form.get("department", "").strip()
    email = form.get("email", "").strip().lower()
    password = form.get("password", "")
    confirm_password = form.get("confirm_password", "")

    if len(full_name) < 2 or len(full_name) > 100:
        errors.append("Full name must be between 2 and 100 characters.")
    if not student_roll or len(student_roll) > 30:
        errors.append("Student Roll / USN is required (max 30 characters).")
    if not department:
        errors.append("Please select your department.")
    if not is_valid_email(email):
        errors.append("Please enter a valid college email address.")
    if len(password) < 6:
        errors.append("Password must be at least 6 characters long.")
    if password != confirm_password:
        errors.append("Password and confirmation password do not match.")

    cleaned = {
        "full_name": full_name,
        "student_roll": student_roll,
        "department": department,
        "email": email,
        "password": password,
    }
    return errors, cleaned


def validate_event_form(form: Dict[str, str]) -> Tuple[List[str], Optional[Dict]]:
    """Validate and parse admin event creation/update fields."""
    errors: List[str] = []
    title = form.get("title", "").strip()
    category = form.get("category", "").strip()
    event_date_raw = form.get("event_date", "").strip()
    venue = form.get("venue", "").strip()
    capacity_raw = form.get("capacity", "").strip()
    image_url = form.get("image_url", "").strip()
    description = form.get("description", "").strip()

    if len(title) < 3 or len(title) > 150:
        errors.append("Event title must be between 3 and 150 characters.")
    if category not in ALLOWED_CATEGORIES:
        errors.append("Please choose a valid event category.")

    parsed_date = None
    try:
        parsed_date = datetime.strptime(event_date_raw, "%Y-%m-%dT%H:%M")
    except ValueError:
        errors.append("Please provide a valid event date and time.")

    if len(venue) < 2 or len(venue) > 150:
        errors.append("Venue must be between 2 and 150 characters.")

    capacity = 0
    try:
        capacity = int(capacity_raw)
        if capacity < 1 or capacity > 5000:
            errors.append("Capacity must be between 1 and 5000 seats.")
    except ValueError:
        errors.append("Capacity must be a valid whole number.")

    if image_url and not image_url.startswith(ALLOWED_IMAGE_PREFIXES):
        errors.append("Banner image path must be a valid preset or URL.")

    if len(description) < 10 or len(description) > 1000:
        errors.append("Description must be between 10 and 1000 characters.")

    if errors:
        return errors, None

    return [], {
        "title": title,
        "category": category,
        "event_date": parsed_date,
        "venue": venue,
        "capacity": capacity,
        "image_url": image_url or None,
        "description": description,
    }


def register_student_for_event(
    student_id: int, event_id: int, responses: Optional[List[Dict[str, str]]] = None
) -> Tuple[str, str]:
    """Attempt to register a student for an event with questionnaire answers.

    Returns a (flash_category, message) tuple while enforcing duplicate
    prevention and event capacity limits.
    """
    event = db.session.get(Event, event_id)
    if not event:
        return "danger", "Selected event was not found."

    existing = Registration.query.filter_by(
        student_id=student_id,
        event_id=event.id,
    ).first()
    if existing:
        return "warning", f"You are already registered for '{event.title}'."

    if event.seats_left <= 0:
        return "danger", f"Sorry, '{event.title}' has reached maximum capacity."

    responses_payload = json.dumps(responses) if responses else None
    registration = Registration(
        student_id=student_id,
        event_id=event.id,
        responses_json=responses_payload,
    )
    try:
        db.session.add(registration)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return "warning", f"Duplicate registration prevented for '{event.title}'."

    return "success", f"Successfully registered for '{event.title}'!"


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not g.current_user:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)

    return wrapped


def student_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not g.current_user:
            flash("Please log in as a student to continue.", "warning")
            return redirect(url_for("auth.login"))
        if g.current_user.role != "student":
            flash("This area is reserved for students.", "danger")
            return redirect(url_for("admin.dashboard"))
        return view_func(*args, **kwargs)

    return wrapped


def admin_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not g.current_user:
            flash("Administrator authentication required.", "warning")
            return redirect(url_for("auth.admin_login"))
        if g.current_user.role != "admin":
            flash("Access denied. Administrator privileges required.", "danger")
            return redirect(url_for("student.dashboard"))
        return view_func(*args, **kwargs)

    return wrapped
