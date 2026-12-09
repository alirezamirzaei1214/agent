"""Chat with the agent in the terminal — the Part-3 acceptance test.
Usage:  python scripts/chat_cli.py
Requires seeded data (scripts/seed_demo.py or the seed one-liner in README).
Commands: /exit to quit, /intent shows last detected intent."""
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.session import SessionLocal, create_all  # noqa: E402
from app.agent.orchestrator import handle_message  # noqa: E402
from app.models.clinic import Clinic  # noqa: E402


def main() -> None:
    create_all()
    db = SessionLocal()
    clinic = db.query(Clinic).first()
    if not clinic:
        print("No clinic found. Run the seed command from README first.")
        return
    thread = input(f"Chat with {clinic.name} (thread {str(uuid.uuid4())[:8]}).\n"
                   "Type /exit to quit.\n> ").strip() or f"cli-{uuid.uuid4().hex[:6]}"
    print("---")
    while True:
        try:
            text = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text == "/exit":
            break
        result = handle_message(db, clinic.id, "web_widget", thread, text)
        print("agent>", result["reply"])
        if result.get("handoff"):
            print(f"[handoff ticket created: {result['handoff']['ticket_id'][:8]}]")
    print("bye!")


if __name__ == "__main__":
    main()
