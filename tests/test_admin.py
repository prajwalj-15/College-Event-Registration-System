import html
from app.config import build_database_uri
from app.models import Event, Notification, User, db


def login_admin(client):
    return client.post(
        "/admin/login",
        data={"email": "admin@college.edu", "password": "Admin@123"},
        follow_redirects=True,
    )


def test_admin_event_crud_capacity_and_stats(client, app):
    login_admin(client)

    # Create event
    create_resp = client.post(
        "/admin/events/create",
        data={
            "title": "DevOps & Docker Bootcamp",
            "category": "Technology",
            "event_date": "2027-01-15T10:30",
            "venue": "Cloud Lab 1",
            "capacity": "50",
            "image_url": "images/tech-symposium.svg",
            "description": "Hands-on containerization, CI/CD pipelines, and cloud deployment workshop.",
        },
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    assert "created successfully" in create_resp.get_data(as_text=True)

    with app.app_context():
        created = Event.query.filter_by(title="DevOps & Docker Bootcamp").first()
        assert created is not None
        event_id = created.id

        # Event with 2 registrations (AI & Cloud Symposium) cannot shrink capacity to 1
        popular = Event.query.filter_by(title="AI & Cloud Symposium 2026").first()
        popular_id = popular.id

    shrink_resp = client.post(
        f"/admin/events/{popular_id}/update",
        data={
            "title": "AI & Cloud Symposium 2026",
            "category": "Technology",
            "event_date": "2027-02-01T10:00",
            "venue": "Main Auditorium, Block A",
            "capacity": "1",
            "image_url": "images/tech-symposium.svg",
            "description": "Updated symposium description with valid length.",
        },
        follow_redirects=True,
    )
    assert "Cannot set capacity to 1" in shrink_resp.get_data(as_text=True)

    # Update newly created event
    update_resp = client.post(
        f"/admin/events/{event_id}/update",
        data={
            "title": "DevOps & Docker Bootcamp v2",
            "category": "Workshop",
            "event_date": "2027-01-16T11:00",
            "venue": "Cloud Lab 2",
            "capacity": "75",
            "image_url": "images/robotics-expo.svg",
            "description": "Updated hands-on workshop covering Docker Compose and Render.",
        },
        follow_redirects=True,
    )
    assert "Updated 'DevOps & Docker Bootcamp v2' successfully." in html.unescape(
        update_resp.get_data(as_text=True)
    )

    # Stats API
    stats_resp = client.get("/admin/api/stats")
    assert stats_resp.status_code == 200
    payload = stats_resp.get_json()
    assert payload["summary"]["total_events"] == 7
    assert payload["summary"]["total_registrations"] == 4

    # Delete event
    del_resp = client.post(f"/admin/events/{event_id}/delete", follow_redirects=True)
    assert "Deleted event" in del_resp.get_data(as_text=True)


def test_health_and_mysql_uri_builder(client, monkeypatch):
    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.get_json()["status"] == "ok"

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("MYSQL_HOST", "db.internal")
    monkeypatch.setenv("MYSQL_PORT", "3306")
    monkeypatch.setenv("MYSQL_USER", "college_user")
    monkeypatch.setenv("MYSQL_PASSWORD", "p@ssword")
    monkeypatch.setenv("MYSQL_DATABASE", "college_events")
    uri = build_database_uri()
    assert uri.startswith("mysql+pymysql://college_user:p%40ssword@db.internal:3306/college_events")


def test_admin_student_overview_and_targeted_event_notifications(client, app):
    login_admin(client)

    # Admin dashboard shows per-student registration counts and event names
    dash_resp = client.get("/admin/dashboard")
    assert dash_resp.status_code == 200
    dash_html = dash_resp.get_data(as_text=True)
    assert "Student Registration Overview" in dash_html
    assert "Aarav Sharma" in dash_html
    assert "2 Events" in dash_html
    assert "Campus HackFest 24H" in dash_html

    # Target an event where Aarav is registered (HackFest) and Diya is NOT registered
    with app.app_context():
        hackfest = Event.query.filter_by(title="Campus HackFest 24H").first()
        cultural = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        assert hackfest is not None and cultural is not None
        hackfest_id = hackfest.id
        cultural_id = cultural.id
        aarav = User.query.filter_by(email="aarav.sharma@college.edu").first()
        diya = User.query.filter_by(email="diya.verma@college.edu").first()
        aarav_id = aarav.id
        diya_id = diya.id

    # Sending message to an event with 0 registrations warns and sends nothing
    empty_msg_resp = client.post(
        "/admin/messages/send",
        data={
            "event_id": str(cultural_id),
            "subject": "Stage Check",
            "message": "Please report early at the amphitheatre.",
        },
        follow_redirects=True,
    )
    assert "No students are currently registered" in html.unescape(empty_msg_resp.get_data(as_text=True))

    # Sending message to HackFest delivers notification only to HackFest registrants (Aarav)
    send_resp = client.post(
        "/admin/messages/send",
        data={
            "event_id": str(hackfest_id),
            "subject": "HackFest Reporting Time Updated",
            "message": "Check-in starts at 8:30 AM in Innovation Center.",
        },
        follow_redirects=True,
    )
    assert send_resp.status_code == 200
    send_html = send_resp.get_data(as_text=True)
    assert "Notification sent to 1 registered student(s)" in send_html
    assert "HackFest Reporting Time Updated" in send_html

    with app.app_context():
        aarav_notifs = Notification.query.filter_by(user_id=aarav_id).all()
        diya_notifs = Notification.query.filter_by(user_id=diya_id).all()
        assert len(aarav_notifs) == 1
        assert aarav_notifs[0].title == "HackFest Reporting Time Updated"
        assert aarav_notifs[0].is_read is False
        assert len(diya_notifs) == 0
        notif_id = aarav_notifs[0].id

    # Log out admin and log in as Diya -> should NOT see HackFest admin message
    client.get("/logout")
    client.post(
        "/login",
        data={"email": "diya.verma@college.edu", "password": "Student@123"},
        follow_redirects=True,
    )
    diya_notif_html = client.get("/notifications").get_data(as_text=True)
    assert "HackFest Reporting Time Updated" not in diya_notif_html

    # Log in as Aarav -> SHOULD see HackFest admin message and mark it read
    client.get("/logout")
    client.post(
        "/login",
        data={"email": "aarav.sharma@college.edu", "password": "Student@123"},
        follow_redirects=True,
    )
    aarav_notif_html = client.get("/notifications").get_data(as_text=True)
    assert "HackFest Reporting Time Updated" in aarav_notif_html
    assert "Check-in starts at 8:30 AM in Innovation Center." in aarav_notif_html
    assert "Unread" in aarav_notif_html

    read_resp = client.post(f"/notifications/{notif_id}/read", follow_redirects=True)
    assert read_resp.status_code == 200
    with app.app_context():
        assert db.session.get(Notification, notif_id).is_read is True
