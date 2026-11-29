from sqlalchemy import select

from app.core.session import SessionLocal
from app.models import User


db = SessionLocal()

try:
    statement = select(User)

    result = db.execute(statement)

    users = result.scalars().all()

    for user in users:
        print(user.user_id, user.username, user.email)

finally:
    db.close()
