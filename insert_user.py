
from app.core.session import SessionLocal
from app.models import User

db = SessionLocal()

try:
    new_user = User(
        username="TestUser",
        email="test@example.com",
        password_hash="placeholder_hash"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    print("User inserted successfully!")
    print("Generated User ID:", new_user.user_id)

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()
