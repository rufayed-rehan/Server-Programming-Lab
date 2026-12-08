import os
from sqlmodel import Session, select
from database import engine
from models import User

PROJECT_NAME = os.environ["PROJECT_NAME"].lower()

ROLE_MAPPING = {
    "civicfix": {
        "priv1@example.com": "staff",
    }
}

if PROJECT_NAME not in ROLE_MAPPING:
    raise ValueError("Invalid PROJECT_NAME")

with Session(engine) as session:
    for email, role in ROLE_MAPPING[PROJECT_NAME].items():
        user = session.exec(
            select(User).where(User.email == email)
        ).first()

        if user is None:
            print(f"Account not found: {email}")
            continue

        user.role = role
        session.add(user)
        print(f"{email} -> {role}")

    session.commit()

print("Seeding completed.")
