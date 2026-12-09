"""A receipt image alone NEVER confirms an appointment; verified payment does."""


def _make_temp(client, auth):
    from datetime import datetime, timedelta, timezone
    services = client.get("/api/clinic/services", headers=auth).json()
    laser = next(s for s in services if "Laser" in s["name"])
    f = (datetime.now(timezone.utc) + timedelta(days=6)).isoformat()
    t = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
    slot = client.get("/api/bookings/slots", headers=auth,
                      params={"service_id": laser["id"], "date_from": f, "date_to": t}).json()["slots"][0]
    customers = client.get("/api/customers", headers=auth).json()["items"]
    r = client.post("/api/bookings/temp", headers=auth, json={
        "customer_id": customers[0]["id"], "service_id": laser["id"],
        "specialist_id": slot["specialist_id"], "start_at": slot["start_at"]})
    assert r.status_code == 200
    return r.json()


def test_pending_receipt_does_not_confirm(client, auth):
    appt = _make_temp(client, auth)
    r = client.post("/api/payments", headers=auth, json={
        "appointment_id": appt["id"], "amount": appt["deposit_amount"],
        "method": "receipt_image", "receipt_image_url": "https://example.com/r.jpg"})
    assert r.status_code == 200
    payment_id = r.json()["id"]
    r = client.post(f"/api/bookings/{appt['id']}/confirm", headers=auth)
    assert r.status_code == 400  # pending receipt must NOT confirm
    r = client.post(f"/api/payments/{payment_id}/decision",
                    headers=auth, json={"approve": True})
    assert r.status_code == 200
    r = client.post(f"/api/bookings/{appt['id']}/confirm", headers=auth)
    assert r.status_code == 200
    assert r.json()["status"] == "confirmed"


def test_reject_requires_reason(client, auth):
    appt = _make_temp(client, auth)
    r = client.post("/api/payments", headers=auth, json={
        "appointment_id": appt["id"], "amount": appt["deposit_amount"], "method": "in_person"})
    payment_id = r.json()["id"]
    r = client.post(f"/api/payments/{payment_id}/decision", headers=auth,
                    json={"approve": False, "reason": None})
    assert r.status_code == 400  # rejecting without a reason is blocked
