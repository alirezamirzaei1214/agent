"""Seed demo data for the CLI chat and demos."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.session import SessionLocal, create_all  # noqa: E402


def main() -> None:
    create_all()
    db = SessionLocal()
    from app.db.seed import seed
    print(seed(db))


if __name__ == "__main__":
    main()
