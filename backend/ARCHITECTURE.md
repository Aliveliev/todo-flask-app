# Architecture Documentation

## 🏛️ Clean Architecture Overview

This project follows clean architecture principles with strict separation of concerns across 5 layers:

```
┌─────────────────────────────────────────────────────────┐
│                    ROUTE LAYER                          │
│  (Blueprint registration, URL mapping, DI setup)        │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                 CONTROLLER LAYER                        │
│  (HTTP request/response, validation, serialization)     │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                  SERVICE LAYER                          │
│  (Business logic, orchestration, error handling)        │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                REPOSITORY LAYER                         │
│  (Database operations, queries, transactions)           │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                   MODEL LAYER                           │
│  (Database schema, relationships, domain logic)         │
└─────────────────────────────────────────────────────────┘
```

## 📂 Layer Responsibilities

### 1. Route Layer (`routes.py`)

**Purpose:** Define API endpoints and dependency injection

**Responsibilities:**
- Blueprint registration
- URL-to-controller mapping
- Dependency injection setup
- Instantiate repository → service → controller

**Example:**
```python
from flask import Blueprint
from .controller import TodoController
from .service import TodoService
from .repository import TodoRepository

todo_bp = Blueprint('todo', __name__, url_prefix='/api/todos')

# Dependency injection
repository = TodoRepository()
service = TodoService(repository)
controller = TodoController(service)

# Route mapping
todo_bp.add_url_rule('', 'get_todos', controller.get_todos, methods=['GET'])
```

### 2. Controller Layer (`controller.py`)

**Purpose:** Handle HTTP communication

**Responsibilities:**
- Parse request data
- Validate input using schemas
- Call service methods
- Format responses
- Handle JWT decorators
- HTTP status codes

**Must NOT:**
- Contain business logic
- Access database directly
- Create/modify domain objects

**Example:**
```python
class TodoController:
    def __init__(self, service: TodoService):
        self.service = service
        self.create_schema = CreateTodoSchema()

    @jwt_required()
    def create_todo(self):
        user_id = get_jwt_identity()
        data = self.create_schema.load(request.get_json())
        todo = self.service.create_todo(user_id, data['title'], data.get('description'))
        return jsonify(self.todo_response_schema.dump(todo)), 201
```

### 3. Service Layer (`service.py`)

**Purpose:** Implement business logic

**Responsibilities:**
- Business rules enforcement
- Data orchestration
- Authorization logic
- Error handling (raise custom exceptions)
- Call repository methods

**Must NOT:**
- Access `db.session` directly
- Handle HTTP requests/responses
- Perform data validation (schemas do this)

**Example:**
```python
class TodoService:
    def __init__(self, repository: TodoRepository):
        self.repository = repository

    def delete_todo(self, user_id: int, todo_id: int) -> None:
        todo = self.repository.find_by_id(todo_id)
        
        if not todo:
            raise NotFoundException("Todo not found")
        
        if todo.user_id != user_id:
            raise ForbiddenException("You don't have permission")

        self.repository.delete(todo)
```

### 4. Repository Layer (`repository.py`)

**Purpose:** Database abstraction

**Responsibilities:**
- CRUD operations
- Query construction
- Transaction management
- `db.session` handling

**Must NOT:**
- Contain business logic
- Raise business exceptions (only DB errors)
- Know about HTTP or JWT

**Example:**
```python
class TodoRepository:
    def create(self, title: str, description: Optional[str], user_id: int) -> Todo:
        todo = Todo(title=title, description=description, user_id=user_id)
        db.session.add(todo)
        db.session.commit()
        db.session.refresh(todo)
        return todo

    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        return Todo.query.get(todo_id)
```

### 5. Model Layer (`models/`)

**Purpose:** Define data structure

**Responsibilities:**
- Database schema definition
- Relationships
- Domain methods (e.g., password hashing)

**Example:**
```python
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    todos = db.relationship('Todo', back_populates='user')

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), 
                                          bcrypt.gensalt()).decode('utf-8')
```

## 🔄 Request Flow Example

**Scenario:** Create a new todo

```
1. HTTP Request
   POST /api/todos
   Authorization: Bearer {token}
   Body: {"title": "Buy milk"}

2. Route Layer (routes.py)
   ↓ Routes to controller.create_todo()

3. Controller Layer (controller.py)
   ↓ Extract JWT user_id
   ↓ Validate request body with CreateTodoSchema
   ↓ Call service.create_todo(user_id, title, description)

4. Service Layer (service.py)
   ↓ Apply business rules (if any)
   ↓ Call repository.create(title, description, user_id)

5. Repository Layer (repository.py)
   ↓ Create Todo model instance
   ↓ db.session.add(todo)
   ↓ db.session.commit()
   ↓ Return todo object

6. Service Layer
   ↓ Return todo to controller

7. Controller Layer
   ↓ Serialize todo with TodoResponseSchema
   ↓ Return JSON response with 201 status

8. HTTP Response
   201 Created
   Body: {"id": 1, "title": "Buy milk", ...}
```

## 🔐 Authentication Flow

### Registration/Login:
```
Client → POST /api/auth/register
       → Controller validates input
       → Service checks if user exists
       → Repository creates user
       → Service generates JWT tokens
       → Controller returns tokens + user data
```

### Protected Endpoint:
```
Client → GET /api/todos
       → JWT middleware validates token
       → Controller extracts user_id from token
       → Service fetches user's todos
       → Repository queries database
       → Controller returns serialized data
```

### Token Refresh:
```
Client → POST /api/auth/refresh
       → JWT middleware validates refresh token
       → Controller extracts user_id
       → Service generates new access token
       → Controller returns new token
```

## 🛡️ Error Handling Architecture

### Custom Exceptions (`exceptions/app_exception.py`)

```python
AppException (base)
├── ValidationException (400)
├── UnauthorizedException (401)
├── ForbiddenException (403)
├── NotFoundException (404)
└── ConflictException (409)
```

### Exception Flow:
```
Service raises AppException
       ↓
Controller propagates (doesn't catch)
       ↓
Global error handler catches
       ↓
Returns JSON response with status code
```

### Example:
```python
# Service raises
raise NotFoundException("Todo not found")

# Global handler catches (in app/__init__.py)
@app.errorhandler(AppException)
def handle_app_exception(error: AppException):
    return jsonify(error.to_dict()), error.status_code

# Client receives
{
  "error": "Todo not found",
  "status_code": 404
}
```

## 🔌 Dependency Injection Pattern

**Manual Constructor Injection**

```python
# routes.py
repository = TodoRepository()           # Create repository
service = TodoService(repository)       # Inject into service
controller = TodoController(service)    # Inject into controller

# This allows:
# - Easy testing (inject mocks)
# - Loose coupling
# - Clear dependencies
```

## 📊 Database Schema

```sql
users
├── id (PK)
├── email (UNIQUE)
├── password_hash
└── created_at

todos
├── id (PK)
├── title
├── description
├── is_completed
├── user_id (FK → users.id)
└── created_at
```

**Relationship:** One user has many todos (1:N)

## 🎯 Design Patterns Used

1. **Application Factory Pattern** (`app/__init__.py`)
   - Create app instance dynamically
   - Configure based on environment

2. **Repository Pattern** (`repository.py`)
   - Abstract data access
   - Hide database implementation

3. **Dependency Injection** (`routes.py`)
   - Manual constructor injection
   - Loose coupling

4. **Data Transfer Objects** (`schemas.py`)
   - Marshmallow schemas for validation/serialization

5. **Service Layer Pattern** (`service.py`)
   - Encapsulate business logic

## 🧪 Testing Strategy

```python
# Test repository with real database
def test_repository():
    repo = TodoRepository()
    todo = repo.create("Test", "Desc", 1)
    assert todo.id is not None

# Test service with mock repository
def test_service():
    mock_repo = Mock(spec=TodoRepository)
    service = TodoService(mock_repo)
    # Test business logic

# Test controller with mock service
def test_controller():
    mock_service = Mock(spec=TodoService)
    controller = TodoController(mock_service)
    # Test HTTP handling
```

## 🔄 Extension Guidelines

### Adding a New Feature Module:

```
1. Create app/api/new_feature/
2. Add model in app/models/
3. Create repository (DB layer)
4. Create service (business logic)
5. Create controller (HTTP layer)
6. Define schemas (validation)
7. Create routes (blueprint + DI)
8. Register blueprint in app/__init__.py
```

### Example: Adding "Categories"

```python
# 1. Model
class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))

# 2. Repository
class CategoryRepository:
    def find_all(self): ...

# 3. Service
class CategoryService:
    def __init__(self, repository): ...

# 4. Controller
class CategoryController:
    def __init__(self, service): ...

# 5. Routes
category_bp = Blueprint('category', __name__)
# ... setup ...

# 6. Register
app.register_blueprint(category_bp)
```

## 📚 Best Practices Implemented

✅ **Separation of Concerns** - Each layer has single responsibility  
✅ **SOLID Principles** - Single responsibility, dependency inversion  
✅ **DRY** - No code duplication  
✅ **Explicit Dependencies** - Clear constructor injection  
✅ **Type Hints** - Python typing throughout  
✅ **Error Handling** - Custom exceptions, global handlers  
✅ **Security** - JWT, password hashing, authorization  
✅ **API Standards** - RESTful conventions, proper status codes  
✅ **Configuration Management** - Environment-based config  
✅ **Database Migrations** - Version-controlled schema changes  

---

This architecture ensures:
- **Maintainability** - Easy to understand and modify
- **Testability** - Each layer can be tested independently
- **Scalability** - Add features without breaking existing code
- **Flexibility** - Swap implementations easily (e.g., change database)
