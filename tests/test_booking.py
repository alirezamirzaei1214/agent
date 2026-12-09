"""Free slots, temp & final booking, double-booking prevention."""
from datetime import datetime, timedelta, timezone


def test_free_slots_positive(client, auth):
    cid = client.seed_info["clinic_id"]
    services = client.get("/api/clinic/services", headers=auth).json()
    laser = next(s for s in services if "Laser" in s["name"])
    f = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    t = (datetime.now(timezone.utc) + timedelta(days=3)).isoformat()
    r = client.get("/api/bookings/slots", headers=auth,
                   params={"service_id": laser["id"], "date_from": f, "date_to": t})
    assert r.status_code == 200
    assert r.json()["count"] > 0


def test_temp_then_double_booking_rejected(client, auth):
    cid = client.seed_info["clinic_id"]
    services = client.get("/api/clinic/services", headers=auth).json()
    laser = next(s for s in services if "Laser" in s["name"])
    f = (datetime.now(timezone.utc) + timedelta(days=4)).isoformat()
    t = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
    slot = client.get("/api/bookings/slots", headers=auth,
                      params={"service_id": laser["id"], "date_from": f, "date_to": t}).json()["slots"][0]
    customers = client.get("/api/customers", headers=auth).json()["items"]
    body = {"customer_id": customers[0]["id"], "service_id": laser["id"],
            "specialist_id": slot["specialist_id"], "start_at": slot["start_at"]}
    r1 = client.post("/api/bookings/temp", headers=auth, json=body)
    assert r1.status_code == 200
    assert r1.json()["status"] == "temp"
    assert r1.json()["expires_at"] is not None  # temp bookings expire
    r2 = client.post("/api/bookings/temp", headers=auth, json=body)
    assert r2.status_code == 400  # double booking blocked


def test_cannot_book_past(client, auth):
    customers = client.get("/api/customers", headers=auth).json()["items"]
    services = client.get("/api/clinic/services", headers=auth).json()
    svc = services[0]
    specialists = client.get("/api/clinic/specialists", headers=auth).json()
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    r = client.post("/api/bookings/temp", headers=auth, json={
        "customer_id": customers[0]["id"], "service_id": svc["id"],
        "specialist_id": specialists[0]["id"], "start_at": past})
    assert r.status_code == 400
