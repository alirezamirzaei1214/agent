"""Test fixtures: fresh in-memory database per session."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["DATABASE_URL"] = "sqlite:///./test_clinic.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-ci-only-32bytes!"

import pytest  # noqa: E402


@pytest.fixture(scope="session")
def client():
    from pathlib import Path
    for f in ["test_clinic.db"]:
        Path(f).unlink(missing_ok=True)
    from fastapi.testclient import TestClient
    from app.db.session import SessionLocal, create_all
    from app.db.seed import seed
    create_all()
    db = SessionLocal()
    info = seed(db)
    db.close()
    from app.main import app
    c = TestClient(app)
    c.seed_info = info
    return c


@pytest.fixture(scope="session")
def auth(client):
    r = client.post("/api/auth/login", json={"username": "admin", "password": "admin1234"})
    assert r.status_code == 200
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
