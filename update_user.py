
from app.core.session import SessionLocal
from app.models import User

db = SessionLocal()

try:
    user = db.get(User, 7)

    if user is not None:
        user.username = "ChaitanyaTest"

        db.commit()
        db.refresh(user)

        print("Username updated successfully!")
        print("New username:", user.username)

    else:
        print("User not found")

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()
