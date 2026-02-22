from typing import List, Dict, Optional
from app.models import Todo
from app.exceptions import NotFoundException, ForbiddenException
from .repository import TodoRepository


class TodoService:
    def __init__(self, repository: TodoRepository):
        self.repository = repository

    def get_user_todos(self, user_id: int) -> List[Todo]:
        return self.repository.find_all_by_user_id(user_id)

    def create_todo(self, user_id: int, title: str, description: Optional[str]) -> Todo:
        return self.repository.create(title, description, user_id)

    def update_todo(self, user_id: int, todo_id: int, update_data: Dict) -> Todo:
        todo = self.repository.find_by_id(todo_id)
        
        if not todo:
            raise NotFoundException("Todo not found")
        
        if todo.user_id != user_id:
            raise ForbiddenException("You don't have permission to update this todo")

        return self.repository.update(todo, **update_data)

    def delete_todo(self, user_id: int, todo_id: int) -> None:
        todo = self.repository.find_by_id(todo_id)
        
        if not todo:
            raise NotFoundException("Todo not found")
        
        if todo.user_id != user_id:
            raise ForbiddenException("You don't have permission to delete this todo")

        self.repository.delete(todo)
