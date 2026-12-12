"""Public demo page: live agent demo for visitors/recruiters.
Resolves the first clinic automatically so the link never breaks
even after re-seeding (SQLite demo)."""
from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.deps import get_db  # noqa: F401 (used via Depends below)
from fastapi import Depends

router = APIRouter()


@router.get("/api/public/clinic-id")
def public_clinic_id(db: Session = Depends(get_db)):
    from app.models.clinic import Clinic
    c = db.query(Clinic).first()
    if not c:
        return {"error": "no clinic seeded"}
    return {"clinic_id": str(c.id), "name": c.name}


@router.get("/demo", response_class=HTMLResponse)
def demo_page(db: Session = Depends(get_db)):
    from app.models.clinic import Clinic
    c = db.query(Clinic).first()
    name = c.name if c else "Clinic"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} — Live AI Receptionist Demo</title>
<style>
  *{{margin:0;box-sizing:border-box}} body{{font-family:'Segoe UI',sans-serif;background:#0f172a;color:#e2e8f0;min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:40px 20px}}
  h1{{font-size:26px;margin-bottom:8px}} .sub{{color:#94a3b8;margin-bottom:28px;text-align:center;max-width:560px;line-height:1.6}}
  .badges{{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-bottom:34px}}
  .badge{{background:#1e293b;border:1px solid #334155;border-radius:999px;padding:7px 16px;font-size:12.5px;color:#c7d2fe}}
  .hint{{background:#1e293b;border-radius:14px;padding:18px 22px;max-width:560px;width:100%;font-size:13.5px;line-height:1.8;color:#cbd5e1}}
  .hint b{{color:#a5b4fc}}
</style></head><body>
<h1>💄 {name}</h1>
<p class="sub">Live AI receptionist demo — the assistant quotes <b>only verified prices</b>, books real appointments, and hands medical questions to humans.</p>
<div class="badges">
  <span class="badge">🤖 AI agent with real tools</span>
  <span class="badge">💷 Verified prices only</span>
  <span class="badge">🔒 Deposit + cancellation rules enforced</span>
  <span class="badge">🏥 Human handoff for medical questions</span>
</div>
<div class="hint">
  <b>Try it:</b> tap the purple <b>💬 Chat</b> button (bottom-right) and ask:<br>
  • “What services do you offer?”<br>
  • “How much is full body laser?”<br>
  • “I want to book a facial for Friday”<br>
  • “Can I take Vitamin A while pregnant?” → see the human handoff
</div>
<div id="w"></div>
<script>
  fetch('/api/public/clinic-id').then(r=>r.json()).then(d=>{{
    var s=document.createElement('script');
    s.src='/static/widget.js';
    s.setAttribute('data-clinic', d.clinic_id);
    s.setAttribute('data-url', window.location.origin);
    document.getElementById('w').appendChild(s);
  }});
</script>
</body></html>"""
