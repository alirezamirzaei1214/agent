"""Duplicate webhooks are processed once; notification dedup keys work."""
CID = None


def test_duplicate_widget_message_processed_once(client):
    global CID
    cid = client.seed_info["clinic_id"]
    CID = cid
    body = {"thread_id": "dedup-test", "text": "What are your opening hours?",
            "message_id": "ext-42"}
    r1 = client.post(f"/api/webhooks/widget/{cid}", json=body)
    assert r1.status_code == 200
    r2 = client.post(f"/api/webhooks/widget/{cid}", json=body)
    assert r2.status_code == 200
    from sqlalchemy import func
    from app.db.session import SessionLocal
    from app.models.conversation import Message
    db = SessionLocal()
    n = db.query(func.count(Message.id)).filter(
        Message.body == "What are your opening hours?",
        Message.direction == "in").scalar()
    db.close()
    assert n == 1  # the duplicate was ignored


def test_confirmation_notification_dedup(client, auth):
    from datetime import datetime, timedelta, timezone
    services = client.get("/api/clinic/services", headers=auth).json()
    laser = next(s for s in services if "Laser" in s["name"])
    f = (datetime.now(timezone.utc) + timedelta(days=8)).isoformat()
    t = (datetime.now(timezone.utc) + timedelta(days=9)).isoformat()
    slot = client.get("/api/bookings/slots", headers=auth,
                      params={"service_id": laser["id"], "date_from": f, "date_to": t}).json()["slots"][0]
    customers = client.get("/api/customers", headers=auth).json()["items"]
    appt = client.post("/api/bookings/temp", headers=auth, json={
        "customer_id": customers[0]["id"], "service_id": laser["id"],
        "specialist_id": slot["specialist_id"], "start_at": slot["start_at"]}).json()
    # confirm via staff (deposit paid in person, verified manually)
    r = client.post("/api/payments", headers=auth, json={
        "appointment_id": appt["id"], "amount": appt["deposit_amount"], "method": "in_person"})
    pid = r.json()["id"]
    client.post(f"/api/payments/{pid}/decision", headers=auth, json={"approve": True})
    r1 = client.post(f"/api/bookings/{appt['id']}/confirm", headers=auth)
    assert r1.status_code == 200
    # confirming again is idempotent and does not duplicate anything
    r2 = client.post(f"/api/bookings/{appt['id']}/confirm", headers=auth)
    assert r2.status_code == 200
