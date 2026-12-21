import html
from app.event_questions import get_eligibility_summary, get_questions_for_event
from app.models import Event, Registration, User, db
from app.qr import generate_qr_matrix, render_qr_svg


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


def test_student_qr_pass_and_participation_certificate(client, app):
    # Verify QR matrix has valid finder pattern and SVG renders cleanly
    matrix = generate_qr_matrix("CampusConnect Pass CC-001-001 | Aarav Sharma")
    size = len(matrix)
    assert size >= 21
    assert matrix[0][0] == 1 and matrix[0][size - 1] == 1 and matrix[size - 1][0] == 1
    assert "<svg" in render_qr_svg("CampusConnect")

    login_student(client)

    with app.app_context():
        aarav = User.query.filter_by(email="aarav.sharma@college.edu").first()
        diya = User.query.filter_by(email="diya.verma@college.edu").first()
        aarav_reg = Registration.query.filter_by(student_id=aarav.id).first()
        diya_reg = Registration.query.filter_by(student_id=diya.id).first()
        assert aarav_reg is not None and diya_reg is not None
        aarav_reg_id = aarav_reg.id
        aarav_pass_code = aarav_reg.pass_code
        aarav_cert_code = aarav_reg.certificate_code
        aarav_event_title = aarav_reg.event.title
        diya_reg_id = diya_reg.id

    # Dashboard and My Registrations pages expose QR Pass & Certificate actions
    dash_html = client.get("/student/dashboard").get_data(as_text=True)
    assert "QR Pass" in dash_html
    assert "Certificate" in dash_html

    regs_html = client.get("/student/registrations").get_data(as_text=True)
    assert aarav_pass_code in regs_html
    assert f"/student/registrations/{aarav_reg_id}/qr.svg" in regs_html
    assert f"/student/registrations/{aarav_reg_id}/certificate" in regs_html

    # Fetch QR SVG inline and as download
    qr_resp = client.get(f"/student/registrations/{aarav_reg_id}/qr.svg")
    assert qr_resp.status_code == 200
    assert qr_resp.mimetype == "image/svg+xml"
    assert "<svg" in qr_resp.get_data(as_text=True)

    qr_dl_resp = client.get(f"/student/registrations/{aarav_reg_id}/qr.svg?download=1")
    assert qr_dl_resp.status_code == 200
    assert f"{aarav_pass_code}-qr-pass.svg" in qr_dl_resp.headers.get("Content-Disposition", "")

    # Fetch Participation Certificate page
    cert_resp = client.get(f"/student/registrations/{aarav_reg_id}/certificate")
    assert cert_resp.status_code == 200
    cert_html = html.unescape(cert_resp.get_data(as_text=True))
    assert "Certificate of Participation" in cert_html
    assert "Aarav Sharma" in cert_html
    assert "CS2024001" in cert_html
    assert aarav_cert_code in cert_html
    assert aarav_event_title in cert_html

    # Student cannot view another student's QR pass or certificate
    other_qr = client.get(f"/student/registrations/{diya_reg_id}/qr.svg", follow_redirects=True)
    assert "not found or unauthorized" in other_qr.get_data(as_text=True)

    other_cert = client.get(
        f"/student/registrations/{diya_reg_id}/certificate", follow_redirects=True
    )
    assert "not found or unauthorized" in other_cert.get_data(as_text=True)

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


def test_student_qr_pass_and_participation_certificate(client, app):
    # Verify QR matrix has valid finder pattern and SVG renders cleanly
    matrix = generate_qr_matrix("CampusConnect Pass CC-001-001 | Aarav Sharma")
    size = len(matrix)
    assert size >= 21
    assert matrix[0][0] == 1 and matrix[0][size - 1] == 1 and matrix[size - 1][0] == 1
    assert "<svg" in render_qr_svg("CampusConnect")

    login_student(client)

    with app.app_context():
        aarav = User.query.filter_by(email="aarav.sharma@college.edu").first()
        diya = User.query.filter_by(email="diya.verma@college.edu").first()
        aarav_reg = Registration.query.filter_by(student_id=aarav.id).first()
        diya_reg = Registration.query.filter_by(student_id=diya.id).first()
        assert aarav_reg is not None and diya_reg is not None
        aarav_reg_id = aarav_reg.id
        aarav_pass_code = aarav_reg.pass_code
        aarav_cert_code = aarav_reg.certificate_code
        aarav_event_title = aarav_reg.event.title
        diya_reg_id = diya_reg.id

    # Dashboard and My Registrations pages expose QR Pass & Certificate actions
    dash_html = client.get("/student/dashboard").get_data(as_text=True)
    assert "QR Pass" in dash_html
    assert "Certificate" in dash_html

    regs_html = client.get("/student/registrations").get_data(as_text=True)
    assert aarav_pass_code in regs_html
    assert f"/student/registrations/{aarav_reg_id}/qr.svg" in regs_html
    assert f"/student/registrations/{aarav_reg_id}/certificate" in regs_html

    # Fetch QR SVG inline and as download
    qr_resp = client.get(f"/student/registrations/{aarav_reg_id}/qr.svg")
    assert qr_resp.status_code == 200
    assert qr_resp.mimetype == "image/svg+xml"
    assert "<svg" in qr_resp.get_data(as_text=True)

    qr_dl_resp = client.get(f"/student/registrations/{aarav_reg_id}/qr.svg?download=1")
    assert qr_dl_resp.status_code == 200
    assert f"{aarav_pass_code}-qr-pass.svg" in qr_dl_resp.headers.get("Content-Disposition", "")

    # Fetch Participation Certificate page
    cert_resp = client.get(f"/student/registrations/{aarav_reg_id}/certificate")
    assert cert_resp.status_code == 200
    cert_html = html.unescape(cert_resp.get_data(as_text=True))
    assert "Certificate of Participation" in cert_html
    assert "Aarav Sharma" in cert_html
    assert "CS2024001" in cert_html
    assert aarav_cert_code in cert_html
    assert aarav_event_title in cert_html

    # Student cannot view another student's QR pass or certificate
    other_qr = client.get(f"/student/registrations/{diya_reg_id}/qr.svg", follow_redirects=True)
    assert "not found or unauthorized" in other_qr.get_data(as_text=True)

    other_cert = client.get(
        f"/student/registrations/{diya_reg_id}/certificate", follow_redirects=True
    )
    assert "not found or unauthorized" in other_cert.get_data(as_text=True)
