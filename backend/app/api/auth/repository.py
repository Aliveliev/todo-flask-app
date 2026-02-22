from typing import Optional
from app.models import User
from app.extensions import db


class AuthRepository:
    def find_by_email(self, email: str) -> Optional[User]:
        return User.query.filter_by(email=email).first()

    def create_user(self, email: str, password: str) -> User:
        user = User(email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        db.session.refresh(user)
        return user

    def find_by_id(self, user_id: int) -> Optional[User]:
        return User.query.get(user_id)
