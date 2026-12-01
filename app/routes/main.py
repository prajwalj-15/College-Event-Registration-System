from flask import Blueprint, g, jsonify, render_template
from sqlalchemy import text
from app.models import Event, Registration, db

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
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

    return render_template(
        "index.html",
        events=events,
        categories=categories,
        registered_event_ids=registered_event_ids,
        stats=stats,
    )


@main_bp.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Exception as exc:
        return jsonify({"status": "error", "database": str(exc)}), 500
