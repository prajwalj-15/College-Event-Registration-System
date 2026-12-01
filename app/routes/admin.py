from collections import defaultdict
from flask import Blueprint, flash, g, jsonify, redirect, render_template, request, url_for
from app.models import Event, Registration, User, db
from app.utils import admin_required, validate_event_form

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
    total_students = User.query.filter_by(role="student").count()

    stats, category_stats, department_stats = _compute_admin_metrics(
        events, registrations, total_students
    )

    return render_template(
        "admin/dashboard.html",
        events=events,
        registrations=registrations,
        stats=stats,
        category_stats=category_stats,
        department_stats=department_stats,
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
