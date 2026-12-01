def test_homepage_renders_events_and_assets(client):
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "CampusPulse" in html
    assert "AI &amp; Cloud Symposium 2026" in html or "AI & Cloud Symposium 2026" in html
    assert "Campus HackFest 24H" in html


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
