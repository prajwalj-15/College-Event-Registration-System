from flask import Blueprint, flash, g, redirect, render_template, url_for
from sqlalchemy.exc import IntegrityError
from app.models import Event, Registration, db
from app.utils import student_required

student_bp = Blueprint("student", __name__, url_prefix="/student")


@student_bp.route("/dashboard")
@student_required
def dashboard():
    upcoming_events = Event.query.order_by(Event.event_date.asc()).all()
    my_registrations = (
        Registration.query.filter_by(student_id=g.current_user.id)
        .order_by(Registration.registered_at.desc())
        .all()
    )
    registered_event_ids = {reg.event_id for reg in my_registrations}
    categories = sorted({event.category for event in upcoming_events})
    available_to_join_count = sum(
        1 for ev in upcoming_events if ev.id not in registered_event_ids and ev.seats_left > 0
    )

    return render_template(
        "student/dashboard.html",
        upcoming_events=upcoming_events,
        my_registrations=my_registrations,
        registered_event_ids=registered_event_ids,
        categories=categories,
        available_to_join_count=available_to_join_count,
    )


@student_bp.route("/events/<int:event_id>/register", methods=["POST"])
@student_required
def register_event(event_id: int):
    event = db.session.get(Event, event_id)
    if not event:
        flash("Selected event was not found.", "danger")
        return redirect(url_for("student.dashboard"))

    existing = Registration.query.filter_by(
        student_id=g.current_user.id,
        event_id=event.id,
    ).first()
    if existing:
        flash(f"You are already registered for '{event.title}'.", "warning")
        return redirect(url_for("student.dashboard"))

    if event.seats_left <= 0:
        flash(f"Sorry, '{event.title}' has reached maximum capacity.", "danger")
        return redirect(url_for("student.dashboard"))

    registration = Registration(student_id=g.current_user.id, event_id=event.id)
    try:
        db.session.add(registration)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash(f"Duplicate registration prevented for '{event.title}'.", "warning")
        return redirect(url_for("student.dashboard"))

    flash(f"Successfully registered for '{event.title}'!", "success")
    return redirect(url_for("student.dashboard"))


@student_bp.route("/registrations/<int:registration_id>/cancel", methods=["POST"])
@student_required
def cancel_registration(registration_id: int):
    registration = Registration.query.filter_by(
        id=registration_id,
        student_id=g.current_user.id,
    ).first()
    if not registration:
        flash("Registration record not found or unauthorized.", "danger")
        return redirect(url_for("student.dashboard"))

    event_title = registration.event.title
    db.session.delete(registration)
    db.session.commit()
    flash(f"Cancelled your registration for '{event_title}'.", "info")
    return redirect(url_for("student.dashboard"))
