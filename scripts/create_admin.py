"""Create the first clinic + owner account for a real deployment."""
import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.security import hash_password  # noqa: E402
from app.db.session import SessionLocal, create_all  # noqa: E402
from app.models.clinic import Clinic  # noqa: E402
from app.models.user import User  # noqa: E402


def main() -> None:
    create_all()
    db = SessionLocal()
    name = input("Clinic name: ").strip() or "My Clinic"
    clinic = Clinic(name=name)
    db.add(clinic)
    db.flush()
    username = input("Admin username: ").strip() or "admin"
    password = getpass.getpass("Password: ") or "changeme123"
    db.add(User(clinic_id=clinic.id, full_name="Owner", username=username,
                password_hash=hash_password(password), role="owner"))
    db.commit()
    print(f"Done. clinic_id={clinic.id}  login={username}")


if __name__ == "__main__":
    main()
