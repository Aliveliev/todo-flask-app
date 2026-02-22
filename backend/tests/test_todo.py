"""
Tests for Todo API
"""
import pytest


class TestTodoList:
    """Test getting todos list"""
    
    def test_get_todos_success(self, client, auth_headers, test_todo):
        """Test getting user's todos"""
        response = client.get('/api/todos', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]['title'] == 'Test Todo'
    
    def test_get_todos_empty(self, client, auth_headers):
        """Test getting todos when user has none"""
        response = client.get('/api/todos', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_get_todos_unauthorized(self, client):
        """Test getting todos without authentication"""
        response = client.get('/api/todos')
        
        assert response.status_code == 401


class TestTodoCreate:
    """Test creating todos"""
    
    def test_create_todo_success(self, client, auth_headers):
        """Test successful todo creation"""
        response = client.post('/api/todos', 
            headers=auth_headers,
            json={
                'title': 'New Todo',
                'description': 'New Description'
            }
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['title'] == 'New Todo'
        assert data['description'] == 'New Description'
        assert data['is_completed'] is False
    
    def test_create_todo_without_description(self, client, auth_headers):
        """Test creating todo without description"""
        response = client.post('/api/todos', 
            headers=auth_headers,
            json={
                'title': 'Todo without description'
            }
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['title'] == 'Todo without description'
        assert data['description'] is None
    
    def test_create_todo_missing_title(self, client, auth_headers):
        """Test creating todo without title"""
        response = client.post('/api/todos', 
            headers=auth_headers,
            json={
                'description': 'Description only'
            }
        )
        
        assert response.status_code == 400
    
    def test_create_todo_unauthorized(self, client):
        """Test creating todo without authentication"""
        response = client.post('/api/todos', json={
            'title': 'Unauthorized Todo'
        })
        
        assert response.status_code == 401


class TestTodoUpdate:
    """Test updating todos"""
    
    def test_update_todo_success(self, client, auth_headers, test_todo):
        """Test successful todo update"""
        response = client.put(f'/api/todos/{test_todo.id}',
            headers=auth_headers,
            json={
                'title': 'Updated Title',
                'description': 'Updated Description',
                'is_completed': True
            }
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['title'] == 'Updated Title'
        assert data['description'] == 'Updated Description'
        assert data['is_completed'] is True
    
    def test_update_todo_partial(self, client, auth_headers, test_todo):
        """Test partial todo update"""
        response = client.put(f'/api/todos/{test_todo.id}',
            headers=auth_headers,
            json={
                'is_completed': True
            }
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['title'] == 'Test Todo'  # Original title
        assert data['is_completed'] is True
    
    def test_update_nonexistent_todo(self, client, auth_headers):
        """Test updating non-existent todo"""
        response = client.put('/api/todos/99999',
            headers=auth_headers,
            json={
                'title': 'Updated Title'
            }
        )
        
        assert response.status_code == 404
    
    def test_update_todo_unauthorized(self, client, test_todo):
        """Test updating todo without authentication"""
        response = client.put(f'/api/todos/{test_todo.id}',
            json={
                'title': 'Unauthorized Update'
            }
        )
        
        assert response.status_code == 401
    
    def test_update_other_user_todo(self, client, db_session, test_todo):
        """Test updating another user's todo"""
        from app.models import User
        
        # Create another user
        other_user = User(email='other@example.com')
        other_user.set_password('password123')
        db_session.session.add(other_user)
        db_session.session.commit()
        
        # Login as other user
        login_response = client.post('/api/auth/login', json={
            'email': 'other@example.com',
            'password': 'password123'
        })
        other_token = login_response.get_json()['access_token']
        
        # Try to update first user's todo
        response = client.put(f'/api/todos/{test_todo.id}',
            headers={'Authorization': f'Bearer {other_token}'},
            json={
                'title': 'Hacked Title'
            }
        )
        
        assert response.status_code == 403


class TestTodoDelete:
    """Test deleting todos"""
    
    def test_delete_todo_success(self, client, auth_headers, test_todo):
        """Test successful todo deletion"""
        response = client.delete(f'/api/todos/{test_todo.id}',
            headers=auth_headers
        )
        
        assert response.status_code == 200
        
        # Verify todo is deleted
        get_response = client.get('/api/todos', headers=auth_headers)
        data = get_response.get_json()
        assert len(data) == 0
    
    def test_delete_nonexistent_todo(self, client, auth_headers):
        """Test deleting non-existent todo"""
        response = client.delete('/api/todos/99999',
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_delete_todo_unauthorized(self, client, test_todo):
        """Test deleting todo without authentication"""
        response = client.delete(f'/api/todos/{test_todo.id}')
        
        assert response.status_code == 401
    
    def test_delete_other_user_todo(self, client, db_session, test_todo):
        """Test deleting another user's todo"""
        from app.models import User
        
        # Create another user
        other_user = User(email='other@example.com')
        other_user.set_password('password123')
        db_session.session.add(other_user)
        db_session.session.commit()
        
        # Login as other user
        login_response = client.post('/api/auth/login', json={
            'email': 'other@example.com',
            'password': 'password123'
        })
        other_token = login_response.get_json()['access_token']
        
        # Try to delete first user's todo
        response = client.delete(f'/api/todos/{test_todo.id}',
            headers={'Authorization': f'Bearer {other_token}'}
        )
        
        assert response.status_code == 403
