import pytest
from app import create_app
from app.config import TestingConfig
from app.models import db
from app.seed import seed_demo_data


@pytest.fixture
def app():
    application = create_app(TestingConfig)
    with application.app_context():
        db.create_all()
        seed_demo_data()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
