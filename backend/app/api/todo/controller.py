from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
from app.exceptions import ValidationException
from .schemas import CreateTodoSchema, UpdateTodoSchema, TodoResponseSchema
from .service import TodoService


class TodoController:
    def __init__(self, service: TodoService):
        self.service = service
        self.create_schema = CreateTodoSchema()
        self.update_schema = UpdateTodoSchema()
        self.todo_response_schema = TodoResponseSchema()

    @jwt_required()
    def get_todos(self):
        user_id = int(get_jwt_identity())
        todos = self.service.get_user_todos(user_id)
        return self.todo_response_schema.dump(todos, many=True), 200

    @jwt_required()
    def create_todo(self):
        user_id = int(get_jwt_identity())

        try:
            data = self.create_schema.load(request.get_json())
        except ValidationError as err:
            raise ValidationException(str(err.messages))

        todo = self.service.create_todo(user_id, data['title'], data.get('description'))
        return self.todo_response_schema.dump(todo), 201

    @jwt_required()
    def update_todo(self, todo_id: int):
        user_id = int(get_jwt_identity())

        try:
            data = self.update_schema.load(request.get_json())
        except ValidationError as err:
            raise ValidationException(str(err.messages))

        todo = self.service.update_todo(user_id, todo_id, data)
        return self.todo_response_schema.dump(todo), 200

    @jwt_required()
    def delete_todo(self, todo_id: int):
        user_id = int(get_jwt_identity())
        self.service.delete_todo(user_id, todo_id)
        return {'message': 'Todo deleted successfully'}, 200
