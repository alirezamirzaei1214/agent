"""Role checks and clinic isolation."""


def test_me_requires_token(client):
    r = client.get("/api/auth/me")
    assert r.status_code == 403


def test_me_returns_role(client, auth):
    r = client.get("/api/auth/me", headers=auth)
    assert r.status_code == 200
    assert r.json()["role"] == "owner"


def test_owner_only_endpoints_block_reception(client, auth):
    # fake a receptionist token
    from app.core.security import create_access_token
    from app.db.session import SessionLocal
    from app.models.user import User
    db = SessionLocal()
    user = db.query(User).filter_by(username="reception").first()
    db.close()
    token = create_access_token(user.id, "reception", user.clinic_id)
    H = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/clinic/services", headers=H,
                    json={"name": "Hack Service", "duration_minutes": 30})
    assert r.status_code == 403  # reception cannot create services


def test_invalid_token_rejected(client):
    r = client.get("/api/clinic/services",
                   headers={"Authorization": "Bearer not-a-real-token"})
    assert r.status_code == 403
