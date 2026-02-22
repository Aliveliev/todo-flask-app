from marshmallow import Schema, fields, validate


class CreateTodoSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    description = fields.Str(allow_none=True)


class UpdateTodoSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=200))
    description = fields.Str(allow_none=True)
    is_completed = fields.Bool()


class TodoResponseSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str()
    description = fields.Str()
    is_completed = fields.Bool()
    user_id = fields.Int(dump_only=True)
    created_at = fields.Str(dump_only=True)  # str замість DateTime — SQLite повертає рядок
