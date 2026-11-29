
from app.core.session import SessionLocal
from app.models import User

db = SessionLocal()

try:
    user = db.get(User, 7)

    if user is not None:
        print("Username:", user.username)
        print("Email:", user.email)
    else:
        print("User not found")

finally:
    db.close()
