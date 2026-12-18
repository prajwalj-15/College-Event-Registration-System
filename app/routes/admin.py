from collections import defaultdict
from flask import Blueprint, flash, g, jsonify, redirect, render_template, request, url_for
from app.models import Event, EventMessage, Notification, Registration, User, db
from app.utils import (
    admin_required,
    build_calendar_events_data,
    build_user_notifications,
    validate_event_form,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _compute_admin_metrics(events, registrations, total_students):
    total_registrations = len(registrations)
    total_capacity = sum(e.capacity for e in events)
    utilization_pct = round((total_registrations / total_capacity) * 100) if total_capacity > 0 else 0

    cat_map = defaultdict(lambda: {"events_count": 0, "registrations": 0})
    for ev in events:
        cat_map[ev.category]["events_count"] += 1
        cat_map[ev.category]["registrations"] += ev.registered_count

    category_stats = []
    for cat, data in sorted(cat_map.items()):
        share_pct = round((data["registrations"] / total_registrations) * 100) if total_registrations > 0 else 0
        category_stats.append(
            {
                "category": cat,
                "events_count": data["events_count"],
                "registrations": data["registrations"],
                "share_pct": share_pct,
            }
        )

    dept_map = defaultdict(int)
    for reg in registrations:
        dept = reg.student.department or "Unspecified"
        dept_map[dept] += 1

    department_stats = []
    for dept, count in sorted(dept_map.items(), key=lambda item: item[1], reverse=True):
        share_pct = round((count / total_registrations) * 100) if total_registrations > 0 else 0
        department_stats.append(
            {
                "department": dept,
                "count": count,
                "share_pct": share_pct,
            }
        )

    stats = {
        "total_events": len(events),
        "total_students": total_students,
        "total_registrations": total_registrations,
        "total_capacity": total_capacity,
        "utilization_pct": utilization_pct,
    }
    return stats, category_stats, department_stats


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    events = Event.query.order_by(Event.event_date.asc()).all()
    registrations = (
        Registration.query.order_by(Registration.registered_at.desc()).all()
    )
    students = (
        User.query.filter_by(role="student")
        .order_by(User.full_name.asc())
        .all()
    )
    total_students = len(students)

    stats, category_stats, department_stats = _compute_admin_metrics(
        events, registrations, total_students
    )

    student_summaries = []
    for student in students:
        student_regs = sorted(
            student.registrations,
            key=lambda r: r.event.event_date if r.event else r.registered_at,
        )
        student_summaries.append(
            {
                "student": student,
                "count": len(student_regs),
                "events": [r.event for r in student_regs if r.event],
            }
        )

    sent_messages = (
        EventMessage.query.order_by(EventMessage.created_at.desc()).limit(10).all()
    )

    return render_template(
        "admin/dashboard.html",
        events=events,
        registrations=registrations,
        student_summaries=student_summaries,
        sent_messages=sent_messages,
        stats=stats,
        category_stats=category_stats,
        department_stats=department_stats,
        calendar_events=build_calendar_events_data(events),
        notifications_preview=build_user_notifications(g.current_user)[:4],
    )


@admin_bp.route("/events/create", methods=["POST"])
@admin_required
def create_event():
    errors, cleaned = validate_event_form(request.form)
    if errors:
        for err in errors:
            flash(err, "danger")
        return redirect(url_for("admin.dashboard"))

    event = Event(
        title=cleaned["title"],
        category=cleaned["category"],
        event_date=cleaned["event_date"],
        venue=cleaned["venue"],
        capacity=cleaned["capacity"],
        image_url=cleaned["image_url"],
        description=cleaned["description"],
        created_by=g.current_user.id,
    )
    db.session.add(event)
    db.session.commit()
    flash(f"Event '{event.title}' created successfully!", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/events/<int:event_id>/update", methods=["POST"])
@admin_required
def update_event(event_id: int):
    event = db.session.get(Event, event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("admin.dashboard"))

    errors, cleaned = validate_event_form(request.form)
    if errors:
        for err in errors:
            flash(err, "danger")
        return redirect(url_for("admin.dashboard"))

    if cleaned["capacity"] < event.registered_count:
        flash(
            f"Cannot set capacity to {cleaned['capacity']}: {event.registered_count} students are already registered.",
            "danger",
        )
        return redirect(url_for("admin.dashboard"))

    event.title = cleaned["title"]
    event.category = cleaned["category"]
    event.event_date = cleaned["event_date"]
    event.venue = cleaned["venue"]
    event.capacity = cleaned["capacity"]
    event.image_url = cleaned["image_url"]
    event.description = cleaned["description"]

    db.session.commit()
    flash(f"Updated '{event.title}' successfully.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/events/<int:event_id>/delete", methods=["POST"])
@admin_required
def delete_event(event_id: int):
    event = db.session.get(Event, event_id)
    if not event:
        flash("Event not found.", "danger")
        return redirect(url_for("admin.dashboard"))

    title = event.title
    db.session.delete(event)
    db.session.commit()
    flash(f"Deleted event '{title}' and its registrations.", "info")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/messages/send", methods=["POST"])
@admin_required
def send_event_message():
    raw_event_id = request.form.get("event_id", "").strip()
    subject = request.form.get("subject", "").strip()
    body = request.form.get("message", "").strip()

    if not raw_event_id.isdigit():
        flash("Please select a valid event to notify.", "danger")
        return redirect(url_for("admin.dashboard") + "#event-messages")

    event = db.session.get(Event, int(raw_event_id))
    if not event:
        flash("Selected event was not found.", "danger")
        return redirect(url_for("admin.dashboard") + "#event-messages")

    if len(subject) < 3 or len(subject) > 150:
        flash("Message subject must be between 3 and 150 characters.", "danger")
        return redirect(url_for("admin.dashboard") + "#event-messages")

    if len(body) < 5 or len(body) > 1000:
        flash("Message body must be between 5 and 1000 characters.", "danger")
        return redirect(url_for("admin.dashboard") + "#event-messages")

    registrations = Registration.query.filter_by(event_id=event.id).all()
    if not registrations:
        flash(
            f"No students are currently registered for '{event.title}', so no notification was sent.",
            "warning",
        )
        return redirect(url_for("admin.dashboard") + "#event-messages")

    recipient_ids = {reg.student_id for reg in registrations}
    event_msg = EventMessage(
        event_id=event.id,
        sender_id=g.current_user.id,
        subject=subject,
        message=body,
        recipient_count=len(recipient_ids),
    )
    db.session.add(event_msg)
    db.session.flush()

    for student_id in recipient_ids:
        db.session.add(
            Notification(
                user_id=student_id,
                event_id=event.id,
                event_message_id=event_msg.id,
                title=subject,
                message=body,
            )
        )

    db.session.commit()
    flash(
        f"Notification sent to {len(recipient_ids)} registered student(s) for '{event.title}'.",
        "success",
    )
    return redirect(url_for("admin.dashboard") + "#event-messages")


@admin_bp.route("/api/stats")
@admin_required
def api_stats():
    events = Event.query.order_by(Event.event_date.asc()).all()
    registrations = Registration.query.all()
    total_students = User.query.filter_by(role="student").count()
    stats, category_stats, department_stats = _compute_admin_metrics(
        events, registrations, total_students
    )
    return jsonify(
        {
            "summary": stats,
            "categories": category_stats,
            "departments": department_stats,
        }
    )
