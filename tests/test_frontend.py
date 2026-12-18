def test_homepage_renders_events_and_assets(client):
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "CampusConnect" in html
    assert "AI &amp; Cloud Symposium 2026" in html or "AI & Cloud Symposium 2026" in html
    assert "Campus HackFest 24H" in html
    assert "Event Calendar" in html


def test_events_page_and_search_query(client):
    resp = client.get("/events?q=HackFest")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Explore Upcoming Campus Events" in html
    assert "value=\"HackFest\"" in html
    assert "Event Calendar" in html


def test_static_css_js_and_svg_assets_load(client):
    assets = [
        "/static/css/styles.css",
        "/static/js/main.js",
        "/static/js/student.js",
        "/static/js/admin.js",
        "/static/images/tech-symposium.svg",
        "/static/images/hackathon.svg",
        "/static/images/cultural-fest.svg",
        "/static/images/robotics-expo.svg",
        "/static/images/career-summit.svg",
        "/static/images/sports-meet.svg",
    ]
    for path in assets:
        resp = client.get(path)
        assert resp.status_code == 200, f"Asset failed to load: {path}"


def test_auth_pages_and_404_render(client):
    assert client.get("/login").status_code == 200
    assert client.get("/register").status_code == 200
    assert client.get("/admin/login").status_code == 200
    assert client.get("/nonexistent-route").status_code == 404


def test_student_pages_notifications_and_profile_update(client):
    # Notifications requires login
    guest_notif = client.get("/notifications")
    assert guest_notif.status_code == 302

    # Sign in as demo student
    login_resp = client.post(
        "/login",
        data={"email": "aarav.sharma@college.edu", "password": "Student@123"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    dash_html = login_resp.get_data(as_text=True)
    assert "My Registration Summary" in dash_html
    assert "Event Calendar" in dash_html

    # My Registrations page
    reg_page = client.get("/student/registrations")
    assert reg_page.status_code == 200
    reg_html = reg_page.get_data(as_text=True)
    assert "Registered Events &amp; Event Passes" in reg_html
    assert "AI &amp; Cloud Symposium 2026" in reg_html or "AI & Cloud Symposium 2026" in reg_html

    # Notifications page
    notif_page = client.get("/notifications")
    assert notif_page.status_code == 200
    assert "Notifications Center" in notif_page.get_data(as_text=True)

    # Profile page GET and POST update
    profile_page = client.get("/student/profile")
    assert profile_page.status_code == 200
    assert "Aarav Sharma" in profile_page.get_data(as_text=True)

    update_resp = client.post(
        "/student/profile",
        data={"full_name": "Aarav S. Sharma", "department": "Information Science"},
        follow_redirects=True,
    )
    assert update_resp.status_code == 200
    updated_html = update_resp.get_data(as_text=True)
    assert "Your student profile has been updated." in updated_html
    assert "Aarav S. Sharma" in updated_html


def test_admin_dashboard_and_notifications_render(client):
    login_resp = client.post(
        "/admin/login",
        data={"email": "admin@college.edu", "password": "Admin@123"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    admin_html = login_resp.get_data(as_text=True)
    assert "Manage College Events &amp; Capacity" in admin_html
    assert "Registered Students Roster" in admin_html
    assert "Event Calendar" in admin_html

    notif_resp = client.get("/notifications")
    assert notif_resp.status_code == 200
    assert "Notifications Center" in notif_resp.get_data(as_text=True)
