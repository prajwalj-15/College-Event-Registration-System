from flask import Blueprint, Response, flash, g, redirect, render_template, request, url_for
from app.event_questions import (
    check_event_eligibility,
    get_eligibility_summary,
    get_questions_for_event,
    validate_event_answers,
)
from app.models import Event, Registration, db
from app.qr import render_qr_svg
from app.utils import (
    ALLOWED_DEPARTMENTS,
    build_calendar_events_data,
    build_user_notifications,
    register_student_for_event,
    student_required,
)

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
        calendar_events=build_calendar_events_data(upcoming_events),
        notifications_preview=build_user_notifications(g.current_user)[:4],
    )


@student_bp.route("/registrations")
@student_required
def registrations():
    my_registrations = (
        Registration.query.filter_by(student_id=g.current_user.id)
        .order_by(Registration.registered_at.desc())
        .all()
    )
    categories_joined = sorted(
        {reg.event.category for reg in my_registrations if reg.event}
    )
    return render_template(
        "student/registrations.html",
        my_registrations=my_registrations,
        categories_joined=categories_joined,
    )


@student_bp.route("/profile", methods=["GET", "POST"])
@student_required
def profile():
    my_registrations = (
        Registration.query.filter_by(student_id=g.current_user.id)
        .order_by(Registration.registered_at.desc())
        .all()
    )
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        department = request.form.get("department", "").strip()

        errors = []
        if len(full_name) < 2 or len(full_name) > 100:
            errors.append("Full name must be between 2 and 100 characters.")
        if not department:
            errors.append("Please select your department.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return (
                render_template(
                    "student/profile.html",
                    my_registrations=my_registrations,
                    departments=ALLOWED_DEPARTMENTS,
                ),
                400,
            )

        g.current_user.full_name = full_name
        g.current_user.department = department
        db.session.commit()
        flash("Your student profile has been updated.", "success")
        return redirect(url_for("student.profile"))

    return render_template(
        "student/profile.html",
        my_registrations=my_registrations,
        departments=ALLOWED_DEPARTMENTS,
    )


@student_bp.route("/profile/password", methods=["POST"])
@student_required
def update_password():
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not g.current_user.check_password(current_password):
        flash("Current password is incorrect.", "danger")
        return redirect(url_for("student.profile"))

    if len(new_password) < 6:
        flash("New password must be at least 6 characters long.", "danger")
        return redirect(url_for("student.profile"))

    if new_password != confirm_password:
        flash("New password and confirmation do not match.", "danger")
        return redirect(url_for("student.profile"))

    g.current_user.set_password(new_password)
    db.session.commit()
    flash("Password updated successfully.", "success")
    return redirect(url_for("student.profile"))


@student_bp.route("/events/<int:event_id>/register", methods=["GET"])
@student_required
def register_event_page(event_id: int):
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

    questions = get_questions_for_event(event)
    return render_template(
        "student/register_event.html",
        event=event,
        questions=questions,
        eligibility_criteria=get_eligibility_summary(event),
        ineligible_reasons=[],
        submitted_values={},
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

    errors, responses = validate_event_answers(event, request.form)
    if errors:
        for err in errors:
            flash(err, "danger")
        return (
            render_template(
                "student/register_event.html",
                event=event,
                questions=get_questions_for_event(event),
                eligibility_criteria=get_eligibility_summary(event),
                ineligible_reasons=[],
                submitted_values=request.form,
            ),
            400,
        )

    is_eligible, ineligible_reasons = check_event_eligibility(event, request.form)
    if not is_eligible:
        flash(
            f"Not eligible for '{event.title}'. Please review the eligibility requirements below.",
            "danger",
        )
        return (
            render_template(
                "student/register_event.html",
                event=event,
                questions=get_questions_for_event(event),
                eligibility_criteria=get_eligibility_summary(event),
                ineligible_reasons=ineligible_reasons,
                submitted_values=request.form,
            ),
            422,
        )

    category, message = register_student_for_event(
        g.current_user.id,
        event_id,
        responses=responses,
    )
    if category == "success":
        message = f"Eligibility verified! {message}"
    flash(message, category)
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


def _build_qr_payload(registration: Registration) -> str:
    student = registration.student
    event = registration.event
    roll = student.student_roll or "N/A"
    return (
        f"CampusConnect Pass {registration.pass_code} | "
        f"{student.full_name} ({roll}) | "
        f"{event.title} | "
        f"{event.formatted_date} | "
        f"{event.venue}"
    )


@student_bp.route("/registrations/<int:registration_id>/qr.svg")
@student_required
def registration_qr(registration_id: int):
    registration = Registration.query.filter_by(
        id=registration_id,
        student_id=g.current_user.id,
    ).first()
    if not registration or not registration.event:
        flash("Registration record not found or unauthorized.", "danger")
        return redirect(url_for("student.registrations"))

    svg_markup = render_qr_svg(_build_qr_payload(registration))
    headers = {"Cache-Control": "no-store"}
    if request.args.get("download") == "1":
        headers["Content-Disposition"] = (
            f'attachment; filename="{registration.pass_code}-qr-pass.svg"'
        )
    return Response(svg_markup, mimetype="image/svg+xml", headers=headers)


@student_bp.route("/registrations/<int:registration_id>/certificate")
@student_required
def registration_certificate(registration_id: int):
    registration = Registration.query.filter_by(
        id=registration_id,
        student_id=g.current_user.id,
    ).first()
    if not registration or not registration.event:
        flash("Registration record not found or unauthorized.", "danger")
        return redirect(url_for("student.registrations"))

    return render_template(
        "student/certificate.html",
        registration=registration,
        event=registration.event,
        student=g.current_user,
    )
