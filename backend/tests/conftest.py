"""
Pytest fixtures for testing Flask application
"""
import pytest
import os
import tempfile
from app import create_app
from app.extensions import db
from app.models import User, Todo


@pytest.fixture(scope='session')
def app():
    """Create application for testing"""
    # Create a temporary file for test database
    db_fd, db_path = tempfile.mkstemp()
    
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['DATABASE_URL'] = f'sqlite:///{db_path}'
    os.environ['JWT_SECRET_KEY'] = 'test-secret-key'
    
    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_path}',
        'JWT_SECRET_KEY': 'test-secret-key',
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()
    
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope='function')
def client(app):
    """Test client for the application"""
    return app.test_client()


@pytest.fixture(scope='function')
def runner(app):
    """Test CLI runner"""
    return app.test_cli_runner()


@pytest.fixture(scope='function')
def db_session(app):
    """Database session for a test"""
    with app.app_context():
        # Clean up database before each test
        db.session.remove()
        db.drop_all()
        db.create_all()
        yield db
        db.session.remove()


@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    user = User(email='test@example.com')
    user.set_password('password123')
    db_session.session.add(user)
    db_session.session.commit()
    return user


@pytest.fixture
def auth_headers(client, test_user):
    """Get authentication headers for test user"""
    response = client.post('/api/auth/login', json={
        'email': 'test@example.com',
        'password': 'password123'
    })
    data = response.get_json()
    return {
        'Authorization': f'Bearer {data["access_token"]}'
    }


@pytest.fixture
def test_todo(db_session, test_user):
    """Create a test todo"""
    todo = Todo(
        title='Test Todo',
        description='Test Description',
        user_id=test_user.id
    )
    db_session.session.add(todo)
    db_session.session.commit()
    return todo
