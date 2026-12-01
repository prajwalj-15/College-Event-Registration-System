import html
from app.config import build_database_uri
from app.models import Event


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
