from flask import Blueprint, flash, g, jsonify, redirect, render_template, request, url_for
from sqlalchemy import text
from app.models import Event, Notification, Registration, db
from app.utils import build_calendar_events_data, build_user_notifications, login_required

main_bp = Blueprint("main", __name__)


def _load_catalog_context():
    events = Event.query.order_by(Event.event_date.asc()).all()
    categories = sorted({event.category for event in events})

    total_registrations = sum(event.registered_count for event in events)
    total_capacity = sum(event.capacity for event in events)

    registered_event_ids = set()
    if g.current_user and g.current_user.role == "student":
        regs = Registration.query.filter_by(student_id=g.current_user.id).all()
        registered_event_ids = {r.event_id for r in regs}

    stats = {
        "total_events": len(events),
        "total_registrations": total_registrations,
        "available_seats": max(0, total_capacity - total_registrations),
        "categories_count": len(categories),
    }
    return events, categories, registered_event_ids, stats


@main_bp.route("/")
def index():
    events, categories, registered_event_ids, stats = _load_catalog_context()
    return render_template(
        "index.html",
        events=events,
        categories=categories,
        registered_event_ids=registered_event_ids,
        stats=stats,
        calendar_events=build_calendar_events_data(events),
    )


@main_bp.route("/events")
def events():
    events_list, categories, registered_event_ids, stats = _load_catalog_context()
    initial_query = request.args.get("q", "").strip()
    initial_category = request.args.get("category", "all").strip() or "all"
    return render_template(
        "events.html",
        events=events_list,
        categories=categories,
        registered_event_ids=registered_event_ids,
        stats=stats,
        initial_query=initial_query,
        initial_category=initial_category,
        calendar_events=build_calendar_events_data(events_list),
    )


@main_bp.route("/notifications")
@login_required
def notifications():
    items = build_user_notifications(g.current_user)
    counts = {
        "all": len(items),
        "message": sum(1 for item in items if item["type"] == "message"),
        "registration": sum(1 for item in items if item["type"] == "registration"),
        "alert": sum(1 for item in items if item["type"] == "alert"),
        "upcoming": sum(1 for item in items if item["type"] == "upcoming"),
    }
    unread_messages = sum(
        1 for item in items if item["type"] == "message" and not item.get("is_read", True)
    )
    return render_template(
        "notifications.html",
        notifications=items,
        counts=counts,
        unread_messages=unread_messages,
    )


@main_bp.route("/notifications/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_notification_read(notif_id: int):
    notif = Notification.query.filter_by(id=notif_id, user_id=g.current_user.id).first()
    if notif and not notif.is_read:
        notif.is_read = True
        db.session.commit()
    return redirect(url_for("main.notifications"))


@main_bp.route("/notifications/read-all", methods=["POST"])
@login_required
def mark_all_notifications_read():
    Notification.query.filter_by(user_id=g.current_user.id, is_read=False).update(
        {"is_read": True}
    )
    db.session.commit()
    flash("All organizer messages marked as read.", "info")
    return redirect(url_for("main.notifications"))


@main_bp.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as exc:
        return jsonify({"status": "error", "database": str(exc)}), 500
