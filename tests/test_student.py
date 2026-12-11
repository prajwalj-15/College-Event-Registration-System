from app.models import Event, Registration, db


def login_student(client, email="aarav.sharma@college.edu", password="Student@123"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_student_register_prevent_duplicate_and_cancel(client, app):
    login_student(client)

    with app.app_context():
        # Event 3 (Aurora Cultural Fest) has no registration for Aarav yet
        target_event = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        assert target_event is not None
        event_id = target_event.id

    # Register for event
    resp = client.post(f"/student/events/{event_id}/register", follow_redirects=True)
    assert resp.status_code == 200
    assert "Successfully registered" in resp.get_data(as_text=True)

    # Attempt duplicate registration
    dup_resp = client.post(f"/student/events/{event_id}/register", follow_redirects=True)
    assert dup_resp.status_code == 200
    assert "already registered" in dup_resp.get_data(as_text=True)

    with app.app_context():
        regs = Registration.query.filter_by(event_id=event_id).all()
        assert len(regs) == 1
        reg_id = regs[0].id

    # Cancel registration
    cancel_resp = client.post(f"/student/registrations/{reg_id}/cancel", follow_redirects=True)
    assert cancel_resp.status_code == 200
    assert "Cancelled your registration" in cancel_resp.get_data(as_text=True)

    with app.app_context():
        assert db.session.get(Registration, reg_id) is None


def test_student_cannot_register_when_event_full(client, app):
    login_student(client)

    with app.app_context():
        event = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        event.capacity = 0
        db.session.commit()
        event_id = event.id

    resp = client.post(f"/student/events/{event_id}/register", follow_redirects=True)
    assert resp.status_code == 200
    assert "reached maximum capacity" in resp.get_data(as_text=True)


def test_login_to_register_auto_enrolls_selected_event(client, app):
    with app.app_context():
        target = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        assert target is not None
        event_id = target.id

    # Homepage renders Login to Register links with event_id for guests
    home_html = client.get("/").get_data(as_text=True)
    assert f"/login?event_id={event_id}" in home_html

    # Login page shows selected event banner
    login_page = client.get(f"/login?event_id={event_id}").get_data(as_text=True)
    assert "Aurora Cultural" in login_page

    # Logging in with event_id automatically registers the student for that event
    resp = client.post(
        "/login",
        data={
            "email": "aarav.sharma@college.edu",
            "password": "Student@123",
            "event_id": str(event_id),
        },
        follow_redirects=True,
    )
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "Welcome back, Aarav Sharma!" in html
    assert "Successfully registered for" in html
    assert "Aurora Cultural" in html
