from app.models import User


def test_student_registration_hashes_password_and_validates(client, app):
    # Invalid mismatch password
    bad_resp = client.post(
        "/register",
        data={
            "full_name": "Kiran Rao",
            "student_roll": "CS2024099",
            "department": "Computer Science",
            "email": "kiran@college.edu",
            "password": "Password123",
            "confirm_password": "Mismatch123",
        },
    )
    assert bad_resp.status_code == 400
    assert "do not match" in bad_resp.get_data(as_text=True)

    # Valid signup
    ok_resp = client.post(
        "/register",
        data={
            "full_name": "Kiran Rao",
            "student_roll": "CS2024099",
            "department": "Computer Science",
            "email": "kiran@college.edu",
            "password": "Password123",
            "confirm_password": "Password123",
        },
        follow_redirects=True,
    )
    assert ok_resp.status_code == 200
    assert "Student account created successfully" in ok_resp.get_data(as_text=True)

    with app.app_context():
        user = User.query.filter_by(email="kiran@college.edu").first()
        assert user is not None
        assert user.password_hash != "Password123"
        assert user.check_password("Password123")

    # Duplicate email prevented
    dup_resp = client.post(
        "/register",
        data={
            "full_name": "Kiran Duplicate",
            "student_roll": "CS2024100",
            "department": "Computer Science",
            "email": "kiran@college.edu",
            "password": "Password123",
            "confirm_password": "Password123",
        },
    )
    assert dup_resp.status_code == 409


def test_role_based_login_and_logout(client):
    # Student cannot log into admin portal
    bad_admin = client.post(
        "/admin/login",
        data={"email": "aarav.sharma@college.edu", "password": "Student@123"},
    )
    assert bad_admin.status_code == 401

    # Student login succeeds
    student_login = client.post(
        "/login",
        data={"email": "aarav.sharma@college.edu", "password": "Student@123"},
        follow_redirects=True,
    )
    assert student_login.status_code == 200
    assert "Welcome, Aarav Sharma" in student_login.get_data(as_text=True)

    # Student blocked from admin dashboard
    blocked = client.get("/admin/dashboard", follow_redirects=True)
    assert "Administrator privileges required" in blocked.get_data(as_text=True)

    # Logout clears session
    logout_resp = client.get("/logout", follow_redirects=True)
    assert "logged out securely" in logout_resp.get_data(as_text=True)
