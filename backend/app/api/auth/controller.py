from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
from app.exceptions import ValidationException
from .schemas import RegisterSchema, LoginSchema, TokenResponseSchema
from .service import AuthService

register_schema = RegisterSchema()
login_schema = LoginSchema()
token_response_schema = TokenResponseSchema()


class AuthController:
    def __init__(self, service: AuthService):
        self.service = service

    def register(self):
        try:
            data = register_schema.load(request.get_json())
        except ValidationError as err:
            raise ValidationException(str(err.messages))

        result = self.service.register(data['email'], data['password'])
        # Повертаємо dict — APIFlask @output сам серіалізує через схему
        return token_response_schema.dump(result), 201

    def login(self):
        try:
            data = login_schema.load(request.get_json())
        except ValidationError as err:
            raise ValidationException(str(err.messages))

        result = self.service.login(data['email'], data['password'])
        return token_response_schema.dump(result), 200

    @jwt_required(refresh=True)
    def refresh(self):
        user_id = get_jwt_identity()
        result = self.service.refresh_access_token(user_id)
        return result, 200
