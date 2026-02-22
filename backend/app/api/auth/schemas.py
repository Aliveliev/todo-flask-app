from marshmallow import Schema, fields, validate, ValidationError


class RegisterSchema(Schema):
    email = fields.Email(required=True, validate=validate.Length(min=5, max=120))
    password = fields.Str(required=True, validate=validate.Length(min=6, max=128))


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(required=True)


class UserResponseSchema(Schema):
    id = fields.Int(dump_only=True)
    email = fields.Email()
    created_at = fields.Str(dump_only=True)  # str замість DateTime — SQLite повертає рядок


class TokenResponseSchema(Schema):
    access_token = fields.Str()
    refresh_token = fields.Str()
    user = fields.Nested(UserResponseSchema)
