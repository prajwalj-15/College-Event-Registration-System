import json
from datetime import datetime
from flask import url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash
from app.event_questions import get_eligibility_summary, get_questions_for_event

db = SQLAlchemy()

CATEGORY_DEFAULT_IMAGES = {
    "Technology": "images/tech-symposium.svg",
    "Hackathon": "images/hackathon.svg",
    "Cultural": "images/cultural-fest.svg",
    "Workshop": "images/robotics-expo.svg",
    "Career": "images/career-summit.svg",
    "Sports": "images/sports-meet.svg",
}


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    student_roll = db.Column(db.String(30), unique=True, nullable=True)
    department = db.Column(db.String(80), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    registrations = db.relationship(
        "Registration",
        back_populates="student",
        cascade="all, delete-orphan",
        lazy=True,
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    event_date = db.Column(db.DateTime, nullable=False, index=True)
    venue = db.Column(db.String(150), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    image_url = db.Column(db.String(255), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    registrations = db.relationship(
        "Registration",
        back_populates="event",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @property
    def registered_count(self) -> int:
        return len(self.registrations)

    @property
    def seats_left(self) -> int:
        return max(0, self.capacity - self.registered_count)

    @property
    def formatted_date(self) -> str:
        return self.event_date.strftime("%b %d, %Y • %I:%M %p")

    @property
    def resolved_image_url(self) -> str:
        if self.image_url:
            if self.image_url.startswith(("http://", "https://", "/")):
                return self.image_url
            return url_for("static", filename=self.image_url)
        default_img = CATEGORY_DEFAULT_IMAGES.get(self.category, "images/default-event.svg")
        return url_for("static", filename=default_img)

    @property
    def registration_questions(self):
        return get_questions_for_event(self)

    @property
    def eligibility_criteria(self):
        return get_eligibility_summary(self)


class Registration(db.Model):
    __tablename__ = "registrations"
    __table_args__ = (
        db.UniqueConstraint("student_id", "event_id", name="uq_student_event"),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    event_id = db.Column(
        db.Integer,
        db.ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    responses_json = db.Column(db.Text, nullable=True)
    registered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    student = db.relationship("User", back_populates="registrations")
    event = db.relationship("Event", back_populates="registrations")

    @property
    def parsed_responses(self):
        if not self.responses_json:
            return []
        try:
            data = json.loads(self.responses_json)
            return data if isinstance(data, list) else []
        except ValueError:
            return []
