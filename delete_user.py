
from app.core.session import SessionLocal
from app.models import User

db = SessionLocal()

try:
    user = db.get(User, 7)

    if user is not None:
        db.delete(user)
        db.commit()

        print("User deleted successfully!")

    else:
        print("User not found")

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()
