"""
Tests for database models
"""
import pytest
from app.models import User, Todo


class TestUserModel:
    """Test User model"""
    
    def test_create_user(self, db_session):
        """Test creating a user"""
        user = User(email='test@example.com')
        user.set_password('password123')
        
        db_session.session.add(user)
        db_session.session.commit()
        
        assert user.id is not None
        assert user.email == 'test@example.com'
        assert user.password_hash is not None
    
    def test_password_hashing(self, db_session):
        """Test password hashing"""
        user = User(email='test@example.com')
        user.set_password('password123')
        
        assert user.password_hash != 'password123'
        assert user.check_password('password123')
        assert not user.check_password('wrongpassword')
    
    def test_user_representation(self, test_user):
        """Test user string representation"""
        assert str(test_user) == '<User test@example.com>'
    
    def test_unique_email(self, db_session, test_user):
        """Test that email must be unique"""
        from sqlalchemy.exc import IntegrityError
        
        duplicate_user = User(email='test@example.com')
        duplicate_user.set_password('password123')
        db_session.session.add(duplicate_user)
        
        with pytest.raises(IntegrityError):
            db_session.session.commit()


class TestTodoModel:
    """Test Todo model"""
    
    def test_create_todo(self, db_session, test_user):
        """Test creating a todo"""
        todo = Todo(
            title='Test Todo',
            description='Test Description',
            user_id=test_user.id
        )
        
        db_session.session.add(todo)
        db_session.session.commit()
        
        assert todo.id is not None
        assert todo.title == 'Test Todo'
        assert todo.description == 'Test Description'
        assert todo.is_completed is False
        assert todo.user_id == test_user.id
        assert todo.created_at is not None
    
    def test_todo_default_values(self, db_session, test_user):
        """Test todo default values"""
        todo = Todo(title='Minimal Todo', user_id=test_user.id)
        
        db_session.session.add(todo)
        db_session.session.commit()
        
        assert todo.description is None
        assert todo.is_completed is False
    
    def test_todo_representation(self, test_todo):
        """Test todo string representation"""
        assert str(test_todo) == '<Todo Test Todo>'
    
    def test_todo_user_relationship(self, test_todo, test_user):
        """Test relationship between todo and user"""
        assert test_todo.user_id == test_user.id
        assert test_todo in test_user.todos
    
    def test_update_todo_timestamp(self, db_session, test_todo):
        """Test that todo can be updated"""
        import time
        
        original_created_at = test_todo.created_at
        
        time.sleep(0.1)
        
        test_todo.title = 'Updated Title'
        db_session.session.commit()
        
        # Created at should not change
        assert test_todo.created_at == original_created_at
