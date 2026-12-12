from app.event_questions import get_eligibility_summary, get_questions_for_event
from app.models import Event, Registration, db


def login_student(client, email="aarav.sharma@college.edu", password="Student@123"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_all_six_events_have_questions_and_eligibility(app):
    with app.app_context():
        events = Event.query.all()
        assert len(events) == 6
        for event in events:
            questions = get_questions_for_event(event)
            criteria = get_eligibility_summary(event)
            assert len(questions) >= 4, f"Expected >= 4 questions for {event.title}"
            assert len(criteria) >= 1, f"Expected eligibility criteria for {event.title}"


def test_student_must_answer_questions_and_pass_eligibility(client, app):
    login_student(client)

    with app.app_context():
        target_event = Event.query.filter_by(title="Aurora Cultural & Music Fest").first()
        assert target_event is not None
        event_id = target_event.id

    # GET questionnaire page renders eligibility requirements and questions
    form_page = client.get(f"/student/events/{event_id}/register")
    assert form_page.status_code == 200
    page_html = form_page.get_data(as_text=True)
    assert "Eligibility Requirements:" in page_html
    assert "How are you participating?" in page_html

    # Empty POST without answers is rejected (does not register directly)
    direct_resp = client.post(f"/student/events/{event_id}/register", data={})
    assert direct_resp.status_code == 400
    assert "Please answer:" in direct_resp.get_data(as_text=True)

    # Ineligible answers (stage performer without audition) are blocked
    ineligible_resp = client.post(
        f"/student/events/{event_id}/register",
        data={
            "q_valid_college_id": "Yes",
            "q_participation_type": "Music / Band Performance",
            "q_audition_status": "No - Not auditioned yet",
            "q_group_name": "Campus Acoustic Club",
            "q_session_slot": "Evening Showcase (5 PM - 8 PM)",
        },
    )
    assert ineligible_resp.status_code == 422
    assert "Eligibility Check Failed" in ineligible_resp.get_data(as_text=True)

    with app.app_context():
        assert Registration.query.filter_by(event_id=event_id).count() == 0

    # Eligible answers complete registration and save responses
    resp = client.post(
        f"/student/events/{event_id}/register",
        data={
            "q_valid_college_id": "Yes",
            "q_participation_type": "Music / Band Performance",
            "q_audition_status": "Yes - Approved / Auditioned",
            "q_group_name": "Campus Acoustic Club",
            "q_session_slot": "Evening Showcase (5 PM - 8 PM)",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "Eligibility verified!" in resp.get_data(as_text=True)

    # Attempt duplicate registration
    dup_resp = client.post(
        f"/student/events/{event_id}/register",
        data={
            "q_valid_college_id": "Yes",
            "q_participation_type": "Audience / Attendee",
            "q_audition_status": "Attending as Audience Only",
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
        assert len(regs[0].parsed_responses) == 5
        reg_id = regs[0].id

    # Cancel registration
    cancel_resp = client.post(f"/student/registrations/{reg_id}/cancel", follow_redirects=True)
    assert cancel_resp.status_code == 200
    assert "Cancelled your registration" in cancel_resp.get_data(as_text=True)

    with app.app_context():
        assert db.session.get(Registration, reg_id) is None


def test_ineligible_blocked_across_career_and_sports(client, app):
    login_student(client)

    with app.app_context():
        career = Event.query.filter_by(title="Campus Placement & Career Summit").first()
        sports = Event.query.filter_by(title="Inter-Department Annual Sports Meet").first()
        career_id = career.id
        sports_id = sports.id

    # 1st Year student is ineligible for Placement & Career Summit
    career_resp = client.post(
        f"/student/events/{career_id}/register",
        data={
            "q_academic_year": "1st Year",
            "q_cgpa_resume_ready": "Yes",
            "q_target_role": "Software Engineer (SDE)",
            "q_resume_clinic": "Yes — Resume Review & Mock Interview",
        },
    )
    assert career_resp.status_code == 422
    assert "3rd Year, Final Year, and Postgraduate" in career_resp.get_data(as_text=True)

    # Medically restricted athlete is ineligible for active sports participation
    sports_resp = client.post(
        f"/student/events/{sports_id}/register",
        data={
            "q_entry_mode": "Individual Entry",
            "q_fitness_confirm": "No - Medical restriction",
            "q_sports_kit": "Yes",
            "q_sport_event": "Track & Field Athletics",
            "q_jersey_size": "M",
        },
    )
    assert sports_resp.status_code == 422
    assert "confirm medical fitness" in sports_resp.get_data(as_text=True)

    with app.app_context():
        assert Registration.query.filter_by(event_id=career_id).count() == 0
        assert Registration.query.filter_by(event_id=sports_id).count() == 0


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
            "q_valid_college_id": "Yes",
            "q_participation_type": "Audience / Attendee",
            "q_audition_status": "Attending as Audience Only",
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
    assert "Eligibility Requirements:" in html

    with app.app_context():
        assert Registration.query.filter_by(event_id=event_id).count() == 0
