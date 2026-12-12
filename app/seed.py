import json
from datetime import datetime, timedelta
from app.models import Event, Registration, User, db


def seed_demo_data() -> None:
    """Populate initial demo admin, students, events, and registrations if database is empty."""
    if User.query.first() is not None or Event.query.first() is not None:
        return

    admin = User(
        full_name="Dr. Meera Kulkarni",
        email="admin@college.edu",
        role="admin",
        department="Student Affairs",
    )
    admin.set_password("Admin@123")

    student1 = User(
        full_name="Aarav Sharma",
        email="aarav.sharma@college.edu",
        role="student",
        student_roll="CS2024001",
        department="Computer Science",
    )
    student1.set_password("Student@123")

    student2 = User(
        full_name="Diya Verma",
        email="diya.verma@college.edu",
        role="student",
        student_roll="EC2024014",
        department="Electronics & Comm",
    )
    student2.set_password("Student@123")

    db.session.add_all([admin, student1, student2])
    db.session.flush()

    now = datetime.utcnow().replace(minute=0, second=0, microsecond=0)
    sample_events = [
        Event(
            title="AI & Cloud Symposium 2026",
            category="Technology",
            event_date=now + timedelta(days=5, hours=10),
            venue="Main Auditorium, Block A",
            capacity=120,
            image_url="images/tech-symposium.svg",
            description="Explore generative AI, Kubernetes cloud architectures, and real-world engineering talks from alumni speakers.",
            created_by=admin.id,
        ),
        Event(
            title="Campus HackFest 24H",
            category="Hackathon",
            event_date=now + timedelta(days=10, hours=9),
            venue="Innovation Center, 3rd Floor",
            capacity=80,
            image_url="images/hackathon.svg",
            description="24-hour coding marathon where teams build and deploy full-stack solutions to campus sustainability challenges.",
            created_by=admin.id,
        ),
        Event(
            title="Aurora Cultural & Music Fest",
            category="Cultural",
            event_date=now + timedelta(days=14, hours=17),
            venue="Open Air Amphitheatre",
            capacity=250,
            image_url="images/cultural-fest.svg",
            description="An evening of live student bands, classical fusion dance, theatre performances, and campus art exhibitions.",
            created_by=admin.id,
        ),
        Event(
            title="Robotics & IoT Hands-on Expo",
            category="Workshop",
            event_date=now + timedelta(days=18, hours=11),
            venue="Mechatronics Lab, Block C",
            capacity=60,
            image_url="images/robotics-expo.svg",
            description="Build and test autonomous line-following bots and ESP32 IoT sensor nodes with guided faculty mentors.",
            created_by=admin.id,
        ),
        Event(
            title="Campus Placement & Career Summit",
            category="Career",
            event_date=now + timedelta(days=22, hours=14),
            venue="Seminar Hall 2, Placement Cell",
            capacity=150,
            image_url="images/career-summit.svg",
            description="Resume clinics, mock technical interviews, and panel Q&A with hiring managers from top software firms.",
            created_by=admin.id,
        ),
        Event(
            title="Inter-Department Annual Sports Meet",
            category="Sports",
            event_date=now + timedelta(days=26, hours=8),
            venue="University Sports Complex",
            capacity=200,
            image_url="images/sports-meet.svg",
            description="Track and field athletics, 3x3 basketball, table tennis, and relay championships across all departments.",
            created_by=admin.id,
        ),
    ]
    db.session.add_all(sample_events)
    db.session.flush()

    db.session.add_all(
        [
            Registration(
                student_id=student1.id,
                event_id=sample_events[0].id,
                responses_json=json.dumps([
                    {"question": "Which symposium track interests you most?", "answer": "Cloud & Kubernetes"},
                    {"question": "Current experience level with Cloud / AI", "answer": "Intermediate"},
                    {"question": "Will you bring a laptop for the live demo?", "answer": "Yes"},
                ]),
            ),
            Registration(
                student_id=student1.id,
                event_id=sample_events[1].id,
                responses_json=json.dumps([
                    {"question": "Team Name (or enter 'Solo / Looking for Team')", "answer": "CloudBuilders"},
                    {"question": "Your primary role in the hackathon", "answer": "Backend / DevOps"},
                    {"question": "Preferred tech stack / tools", "answer": "Python Flask, MySQL, Docker"},
                    {"question": "Meal & overnight accommodation preference", "answer": "Vegetarian (Overnight Stay)"},
                ]),
            ),
            Registration(
                student_id=student2.id,
                event_id=sample_events[0].id,
                responses_json=json.dumps([
                    {"question": "Which symposium track interests you most?", "answer": "Generative AI & LLMs"},
                    {"question": "Current experience level with Cloud / AI", "answer": "Beginner"},
                    {"question": "Will you bring a laptop for the live demo?", "answer": "Yes"},
                ]),
            ),
            Registration(
                student_id=student2.id,
                event_id=sample_events[3].id,
                responses_json=json.dumps([
                    {"question": "Prior Robotics / IoT experience", "answer": "Basic Arduino / ESP32"},
                    {"question": "Preferred hands-on workshop kit", "answer": "ESP32 IoT Sensor Node"},
                    {"question": "Will you bring your own laptop with IDE?", "answer": "Yes, bringing my laptop"},
                ]),
            ),
        ]
    )
    db.session.commit()
