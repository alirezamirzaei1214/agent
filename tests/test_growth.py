"""Growth features refuse to guess with thin data."""


def test_margin_honest_without_costs(client, auth):
    r = client.get("/api/growth/profitability/margin", headers=auth)
    assert r.status_code == 200
    d = r.json()
    # without real cost entries, margin is never stated
    assert d["sufficient"] is False or "ESTIMATED" in d.get("message", "")


def test_advisor_says_when_not_enough_data(client, auth):
    r = client.get("/api/growth/advisor/ask", headers=auth,
                   params={"q": "which services are trending?"})
    assert r.status_code == 200
    d = r.json()
    assert "confidence" in d
    # with tiny data, confidence is honest (none/medium), never "high"
    assert d["confidence"] in ("none", "medium")


def test_funnel_never_divides_by_zero(client, auth):
    r = client.get("/api/growth/lead-conversion/funnel", headers=auth)
    assert r.status_code == 200
    assert "enquiry_to_booking" in r.json()


def test_growth_endpoints_require_auth(client):
    r = client.get("/api/growth/performance")
    assert r.status_code == 403
