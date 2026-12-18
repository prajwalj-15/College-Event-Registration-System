from flask import Flask, g, render_template, session
from sqlalchemy import inspect, text
from app.config import Config
from app.models import User, db
from app.routes.admin import admin_bp
from app.routes.auth import auth_bp
from app.routes.main import main_bp
from app.routes.student import student_bp
from app.seed import seed_demo_data
from app.utils import build_user_notifications


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(config_class)

    db.init_app(app)

    @app.before_request
    def load_current_user():
        user_id = session.get("user_id")
        if user_id:
            g.current_user = db.session.get(User, user_id)
            if not g.current_user:
                session.clear()
        else:
            g.current_user = None

    @app.context_processor
    def inject_user():
        current_user = getattr(g, "current_user", None)
        nav_notifications = []
        if current_user:
            try:
                nav_notifications = build_user_notifications(current_user)
            except Exception:
                nav_notifications = []
        return {
            "current_user": current_user,
            "nav_notifications_count": len(nav_notifications),
            "nav_notifications_preview": nav_notifications[:4],
        }

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    with app.app_context():
        db.create_all()
        _ensure_schema_columns()
        if app.config.get("AUTO_SEED_DEMO_DATA"):
            seed_demo_data()

    return app


def _ensure_schema_columns() -> None:
    """Safely add newly introduced columns to existing local databases."""
    inspector = inspect(db.engine)
    if "registrations" in inspector.get_table_names():
        columns = {col["name"] for col in inspector.get_columns("registrations")}
        if "responses_json" not in columns:
            db.session.execute(text("ALTER TABLE registrations ADD COLUMN responses_json TEXT NULL"))
            db.session.commit()
