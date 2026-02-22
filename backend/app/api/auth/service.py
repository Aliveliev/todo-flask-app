from typing import Dict
from flask_jwt_extended import create_access_token, create_refresh_token
from app.models import User
from app.exceptions import ConflictException, UnauthorizedException
from .repository import AuthRepository


class AuthService:
    def __init__(self, repository: AuthRepository):
        self.repository = repository

    def register(self, email: str, password: str) -> Dict:
        existing_user = self.repository.find_by_email(email)
        if existing_user:
            raise ConflictException("User with this email already exists")

        user = self.repository.create_user(email, password)
        
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user
        }

    def login(self, email: str, password: str) -> Dict:
        user = self.repository.find_by_email(email)
        
        if not user or not user.check_password(password):
            raise UnauthorizedException("Invalid email or password")

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user
        }

    def refresh_access_token(self, user_id: str) -> Dict:
        user = self.repository.find_by_id(int(user_id))
        
        if not user:
            raise UnauthorizedException("User not found")

        access_token = create_access_token(identity=str(user.id))

        return {
            'access_token': access_token
        }
