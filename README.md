# CampusPulse — College Event Registration System

A full-stack **College Event Registration System** built as a DevOps mini project using **HTML, CSS, JavaScript, Python Flask, MySQL, Docker, GitHub Actions, and Render**.

---

## Features

### Student Portal
- **Secure Registration & Login**: Account creation with Roll/USN, department, email validation, and Werkzeug password hashing (`scrypt`).
- **Event Discovery**: Responsive event cards with custom banners, dates, venues, category filters, and live search.
- **Seat Registration**: One-click event registration with live capacity tracking.
- **Duplicate Prevention**: Prevents duplicate bookings at both application and MySQL `UNIQUE(student_id, event_id)` constraint levels.
- **Student Dashboard**: View confirmed registrations and cancel bookings with confirmation modals.

### Admin Portal
- **Dedicated Admin Login**: Role-protected administrator authentication (`/admin/login`).
- **Event CRUD**: Create, edit, and delete college events with modal forms and input validation.
- **Capacity Management**: Prevents lowering capacity below already-registered student counts.
- **Student Roster**: View and filter all registered students by event, name, roll number, or email.
- **Registration Statistics**: Dashboard KPIs, category distribution, department participation bars, and JSON stats endpoint (`/admin/api/stats`).

---

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML5, CSS3, Vanilla JavaScript, SVG Event Banners |
| Backend | Python 3.11+, Flask, Flask-SQLAlchemy, Gunicorn |
| Database | MySQL 8.0 (`PyMySQL` driver; SQLite fallback for isolated local testing) |
| Testing | Pytest |
| Version Control | Git & GitHub |
| CI/CD | GitHub Actions (`.github/workflows/ci-cd.yml`) |
| Containerization | Docker & Docker Compose |
| Deployment | Render (`render.yaml`) |

---

## Project Structure

```text
.
├── .github/
│   └── workflows/
│       └── ci-cd.yml          # Automated test, Docker build & Render deploy pipeline
├── app/
│   ├── __init__.py            # Flask app factory & session loader
│   ├── config.py              # MySQL / DATABASE_URL configuration
│   ├── models.py              # SQLAlchemy User, Event, Registration models
│   ├── seed.py                # Demo data initializer
│   ├── utils.py               # Input validators & role-based access decorators
│   ├── routes/
│   │   ├── main.py            # Public catalog & /health endpoint
│   │   ├── auth.py            # Student & Admin login, registration, logout
│   │   ├── student.py         # Student dashboard, register, cancel
│   │   └── admin.py           # Admin dashboard, event CRUD, stats API
│   ├── static/
│   │   ├── css/styles.css     # Responsive design system
│   │   ├── js/                # Shared, student, and admin scripts
│   │   └── images/            # Custom SVG event cover graphics
│   └── templates/             # Jinja2 HTML templates
├── database/
│   ├── schema.sql             # MySQL 8.0 DDL schema
│   └── seed.sql               # Sample college events, admin & student accounts
├── tests/                     # Pytest suite (frontend, auth, student, admin)
├── .env.example
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── requirements.txt
└── run.py
```

---

## Demo Credentials

| Role | Login URL | Email | Password |
| --- | --- | --- | --- |
| **Student** | `/login` | `aarav.sharma@college.edu` | `Student@123` |
| **Admin** | `/admin/login` | `admin@college.edu` | `Admin@123` |

---

## Local Setup (Without Docker)

1. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # Linux/macOS
   source .venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure MySQL (Optional for local dev; falls back to SQLite if omitted)**
   - Run `database/schema.sql` and `database/seed.sql` on your MySQL 8.0 server:
     ```bash
     mysql -u root -p < database/schema.sql
     mysql -u root -p < database/seed.sql
     ```
   - Copy `.env.example` to `.env` and update your MySQL credentials.

4. **Run the application**
   ```bash
   python run.py
   ```
   Open `http://localhost:5000`.

5. **Run automated tests**
   ```bash
   pytest -v
   ```

---

## Containerized Setup (Docker & Docker Compose)

Run Flask + Gunicorn alongside a dedicated MySQL 8.0 container (automatically initialized with `schema.sql` and `seed.sql`):

```bash
docker compose up --build -d
```

- Web App: `http://localhost:5000`
- Health Check: `http://localhost:5000/health`
- Stop containers:
  ```bash
  docker compose down
  ```

Build and run standalone Docker image:
```bash
docker build -t campuspulse-event-system .
docker run -p 5000:5000 -e SECRET_KEY=mysecret -e DATABASE_URL="mysql+pymysql://user:pass@host:3306/college_events" campuspulse-event-system
```

---

## CI/CD Pipeline (GitHub Actions)

The workflow in `.github/workflows/ci-cd.yml` runs automatically on every `push` or `pull_request` to `main`:
1. **`test`**: Spins up a MySQL 8.0 service container, verifies MySQL connectivity, and executes `pytest -v`.
2. **`docker-build`**: Builds the production `Dockerfile` image using Docker Buildx to validate container packaging.
3. **`deploy-render`**: On pushes to `main`, calls `secrets.RENDER_DEPLOY_HOOK_URL` (when configured in GitHub repository secrets) to trigger an automatic deployment on Render.

---

## Deployment on Render

1. Push this repository to GitHub.
2. In **Render**, click **New + -> Blueprint** (uses `render.yaml`) or **New Web Service** with Runtime = **Docker**.
3. Set environment variables in Render:
   - `SECRET_KEY`: Random secure string (auto-generated via `render.yaml`)
   - `DATABASE_URL`: `mysql+pymysql://<user>:<password>@<mysql-host>:3306/<database>` (from a managed MySQL provider such as Aiven, TiDB Cloud, or Clever Cloud)
   - `AUTO_SEED_DEMO_DATA`: `true`
4. Set Health Check Path to `/health`.
5. Optional: Copy the Render **Deploy Hook URL** into your GitHub repository secret `RENDER_DEPLOY_HOOK_URL` for automatic CD after CI passes.
