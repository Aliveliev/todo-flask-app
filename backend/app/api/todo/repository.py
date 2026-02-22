from typing import List, Optional
from app.models import Todo
from app.extensions import db


class TodoRepository:
    def find_all_by_user_id(self, user_id: int) -> List[Todo]:
        return Todo.query.filter_by(user_id=user_id).order_by(Todo.created_at.desc()).all()

    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        return Todo.query.get(todo_id)

    def create(self, title: str, description: Optional[str], user_id: int) -> Todo:
        todo = Todo(title=title, description=description, user_id=user_id)
        db.session.add(todo)
        db.session.commit()
        db.session.refresh(todo)
        return todo

    def update(self, todo: Todo, **kwargs) -> Todo:
        for key, value in kwargs.items():
            if hasattr(todo, key):
                setattr(todo, key, value)
        db.session.commit()
        db.session.refresh(todo)
        return todo

    def delete(self, todo: Todo) -> None:
        db.session.delete(todo)
        db.session.commit()
