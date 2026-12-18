import json
import re
from datetime import datetime, timedelta
from functools import wraps
from typing import Dict, List, Optional, Tuple
from flask import flash, g, redirect, session, url_for
from sqlalchemy.exc import IntegrityError
from app.models import Event, EventMessage, Notification, Registration, db

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
ALLOWED_CATEGORIES = {"Technology", "Hackathon", "Workshop", "Cultural", "Career", "Sports"}
ALLOWED_DEPARTMENTS = [
    "Computer Science",
    "Information Science",
    "Electronics & Comm",
    "Mechanical Engineering",
    "Civil Engineering",
    "Management Studies",
]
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


def build_calendar_events_data(events: List[Event]) -> List[Dict]:
    """Serialize events into lightweight payloads for the interactive Event Calendar."""
    payload: List[Dict] = []
    for ev in events:
        payload.append(
            {
                "id": ev.id,
                "title": ev.title,
                "category": ev.category,
                "date_iso": ev.event_date.strftime("%Y-%m-%d"),
                "formatted_date": ev.formatted_date,
                "venue": ev.venue,
                "seats_left": ev.seats_left,
                "capacity": ev.capacity,
            }
        )
    return payload


def build_user_notifications(user) -> List[Dict]:
    """Build real-time notifications from database events and registrations."""
    if not user:
        return []

    notifications: List[Dict] = []
    now = datetime.utcnow()

    if user.role == "admin":
        recent_messages = (
            EventMessage.query.order_by(EventMessage.created_at.desc()).limit(4).all()
        )
        for msg in recent_messages:
            event_title = msg.event.title if msg.event else "Event"
            notifications.append(
                {
                    "id": f"admin-msg-{msg.id}",
                    "db_id": None,
                    "type": "message",
                    "badge": f"Sent Notice • {event_title}",
                    "title": msg.subject,
                    "message": f"Sent to {msg.recipient_count} registered student(s): {msg.message}",
                    "timestamp": msg.created_at.strftime("%b %d, %I:%M %p"),
                    "is_read": True,
                    "link": url_for("admin.dashboard") + "#event-messages",
                }
            )

        recent_regs = (
            Registration.query.order_by(Registration.registered_at.desc()).limit(6).all()
        )
        for reg in recent_regs:
            student_name = reg.student.full_name if reg.student else "A student"
            roll = f" ({reg.student.student_roll})" if reg.student and reg.student.student_roll else ""
            event_title = reg.event.title if reg.event else "an event"
            notifications.append(
                {
                    "id": f"admin-reg-{reg.id}",
                    "db_id": None,
                    "type": "registration",
                    "badge": "New Registration",
                    "title": f"{student_name}{roll}",
                    "message": f"Registered for {event_title}.",
                    "timestamp": reg.registered_at.strftime("%b %d, %I:%M %p"),
                    "is_read": True,
                    "link": url_for("admin.dashboard") + "#student-roster",
                }
            )

        for ev in Event.query.order_by(Event.event_date.asc()).all():
            fill_pct = round((ev.registered_count / ev.capacity) * 100) if ev.capacity > 0 else 100
            if ev.seats_left == 0 or fill_pct >= 80:
                notifications.append(
                    {
                        "id": f"admin-cap-{ev.id}",
                        "db_id": None,
                        "type": "alert",
                        "badge": "Capacity Full" if ev.seats_left == 0 else "High Demand",
                        "title": ev.title,
                        "message": f"{ev.registered_count} / {ev.capacity} seats filled ({fill_pct}%).",
                        "timestamp": ev.formatted_date,
                        "is_read": True,
                        "link": url_for("admin.dashboard") + "#manage-events",
                    }
                )
            elif ev.event_date >= now and ev.event_date <= now + timedelta(days=14):
                notifications.append(
                    {
                        "id": f"admin-upcoming-{ev.id}",
                        "db_id": None,
                        "type": "upcoming",
                        "badge": "Upcoming Event",
                        "title": ev.title,
                        "message": f"Scheduled at {ev.venue} • {ev.seats_left} seats remaining.",
                        "timestamp": ev.formatted_date,
                        "is_read": True,
                        "link": url_for("admin.dashboard") + "#manage-events",
                    }
                )
        return notifications

    # Student notifications: Admin event messages come first
    admin_notifs = (
        Notification.query.filter_by(user_id=user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )
    for notif in admin_notifs:
        event_title = notif.event.title if notif.event else "Campus Event"
        sender_name = (
            notif.event_message.sender.full_name
            if notif.event_message and notif.event_message.sender
            else "Event Admin"
        )
        notifications.append(
            {
                "id": f"stu-msg-{notif.id}",
                "db_id": notif.id,
                "type": "message",
                "badge": f"Admin Message • {event_title}",
                "title": notif.title,
                "message": f"{notif.message} — {sender_name}",
                "timestamp": notif.created_at.strftime("%b %d, %I:%M %p"),
                "is_read": notif.is_read,
                "link": url_for("student.registrations"),
            }
        )

    my_regs = (
        Registration.query.filter_by(student_id=user.id)
        .order_by(Registration.registered_at.desc())
        .all()
    )
    registered_ids = {r.event_id for r in my_regs}

    for reg in my_regs:
        if reg.event:
            notifications.append(
                {
                    "id": f"stu-reg-{reg.id}",
                    "db_id": None,
                    "type": "registration",
                    "badge": "Confirmed Seat",
                    "title": reg.event.title,
                    "message": f"Your seat is confirmed at {reg.event.venue} on {reg.event.formatted_date}.",
                    "timestamp": reg.registered_at.strftime("%b %d, %I:%M %p"),
                    "is_read": True,
                    "link": url_for("student.registrations"),
                }
            )

    all_events = Event.query.order_by(Event.event_date.asc()).all()
    for ev in all_events:
        if ev.id in registered_ids:
            continue
        if 0 < ev.seats_left <= 15:
            notifications.append(
                {
                    "id": f"stu-alert-{ev.id}",
                    "db_id": None,
                    "type": "alert",
                    "badge": "Seats Filling Fast",
                    "title": ev.title,
                    "message": f"Only {ev.seats_left} seats left at {ev.venue}.",
                    "timestamp": ev.formatted_date,
                    "is_read": True,
                    "link": url_for("student.register_event_page", event_id=ev.id),
                }
            )
        elif ev.seats_left > 0 and ev.event_date >= now:
            notifications.append(
                {
                    "id": f"stu-open-{ev.id}",
                    "db_id": None,
                    "type": "upcoming",
                    "badge": f"New • {ev.category}",
                    "title": ev.title,
                    "message": f"Open for registration at {ev.venue} ({ev.seats_left} seats available).",
                    "timestamp": ev.formatted_date,
                    "is_read": True,
                    "link": url_for("student.register_event_page", event_id=ev.id),
                }
            )

    return notifications
