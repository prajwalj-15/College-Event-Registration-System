from app.event_questions import get_questions_for_event
from app.models import Event, Registration, db


def login_student(client, email="aarav.sharma@college.edu", password="Student@123"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_all_six_events_have_registration_questions(app):
    with app.app_context():
        events = Event.query.all()
        assert len(events) == 6
        for event in events:
            questions = get_questions_for_event(event)
            assert len(questions) >= 3, f"Expected >= 3 questions for {event.title}"


def test_student_must_answer_questions_cannot_register_directly(client, app):
    login_student(client)

    with app.app_context():
        target_event = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        assert target_event is not None
        event_id = target_event.id

    # GET questionnaire page renders event-specific questions
    form_page = client.get(f"/student/events/{event_id}/register")
    assert form_page.status_code == 200
    assert "How are you participating?" in form_page.get_data(as_text=True)

    # Empty POST without answers is rejected (does not register directly)
    direct_resp = client.post(f"/student/events/{event_id}/register", data={})
    assert direct_resp.status_code == 400
    assert "Please answer:" in direct_resp.get_data(as_text=True)

    with app.app_context():
        assert Registration.query.filter_by(event_id=event_id).count() == 0

    # Valid answers complete registration and save responses
    resp = client.post(
        f"/student/events/{event_id}/register",
        data={
            "q_participation_type": "Music / Band Performance",
            "q_group_name": "Campus Acoustic Club",
            "q_session_slot": "Evening Showcase (5 PM - 8 PM)",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "Successfully registered" in resp.get_data(as_text=True)

    # Attempt duplicate registration with answers
    dup_resp = client.post(
        f"/student/events/{event_id}/register",
        data={
            "q_participation_type": "Audience / Attendee",
            "q_group_name": "Individual",
            "q_session_slot": "Full Festival Pass",
        },
        follow_redirects=True,
    )
    assert dup_resp.status_code == 200
    assert "already registered" in dup_resp.get_data(as_text=True)

    with app.app_context():
        regs = Registration.query.filter_by(event_id=event_id).all()
        assert len(regs) == 1
        assert len(regs[0].parsed_responses) == 3
        assert regs[0].parsed_responses[0]["answer"] == "Music / Band Performance"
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

    resp = client.post(
        f"/student/events/{event_id}/register",
        data={
            "q_participation_type": "Audience / Attendee",
            "q_group_name": "Individual",
            "q_session_slot": "Full Festival Pass",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "reached maximum capacity" in resp.get_data(as_text=True)


def test_login_to_register_redirects_to_event_questions(client, app):
    with app.app_context():
        target = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        assert target is not None
        event_id = target.id

    home_html = client.get("/").get_data(as_text=True)
    assert f"/login?event_id={event_id}" in home_html

    # Logging in with event_id redirects to the questionnaire page instead of direct enrollment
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
    assert "Complete Event Registration" in html
    assert "How are you participating?" in html

    with app.app_context():
        assert Registration.query.filter_by(event_id=event_id).count() == 0
