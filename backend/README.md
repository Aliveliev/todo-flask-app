# Todo Flask App - Production-Ready Backend

A production-ready Flask backend with clean architecture principles, following the **route → controller → service → repository → model** pattern.

## 📁 Project Structure

```
todo-flask-app/
├── app/
│   ├── __init__.py                 # Application factory
│   ├── config.py                   # Configuration management
│   ├── extensions.py               # Flask extensions initialization
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                 # User model
│   │   └── todo.py                 # Todo model
│   ├── exceptions/
│   │   ├── __init__.py
│   │   └── app_exception.py        # Custom exception classes
│   └── api/
│       ├── auth/
│       │   ├── __init__.py
│       │   ├── routes.py           # Auth blueprint & DI setup
│       │   ├── controller.py       # HTTP layer (request/response)
│       │   ├── service.py          # Business logic
│       │   ├── repository.py       # Database operations
│       │   └── schemas.py          # Marshmallow schemas
│       └── todo/
│           ├── __init__.py
│           ├── routes.py           # Todo blueprint & DI setup
│           ├── controller.py       # HTTP layer (request/response)
│           ├── service.py          # Business logic
│           ├── repository.py       # Database operations
│           └── schemas.py          # Marshmallow schemas
├── migrations/                     # Flask-Migrate files (generated)
├── run.py                          # Application entry point
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .gitignore
└── README.md
```

## 🏗️ Architecture

### Clean Architecture Layers:

1. **Routes** (`routes.py`): Blueprint registration & dependency injection setup
2. **Controller** (`controller.py`): Handles HTTP requests/responses, validation
3. **Service** (`service.py`): Contains business logic
4. **Repository** (`repository.py`): Database operations only
5. **Model** (`models/`): SQLAlchemy ORM models

### Key Principles:
- ✅ Separation of concerns
- ✅ Dependency injection (constructor injection)
- ✅ No business logic in controllers
- ✅ No direct `db.session` usage in services
- ✅ Single responsibility per layer
- ✅ Global exception handling

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd todo-flask-app
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Initialize Database

```bash
# For MySQL (recommended for production):
# Create database first: CREATE DATABASE todo_db;

# Initialize migrations
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 4. Run Development Server

```bash
python run.py
# or
flask run
```

Server runs on: `http://localhost:5000`

### 5. Production with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```

## 🧪 Testing

### Запустити всі тести
```bash
pytest
```

### Запустити з coverage
```bash
pytest --cov=app --cov-report=html
open htmlcov/index.html  # Переглянути coverage report
```

### Швидке ручне тестування API
```bash
python3 test_api.py
```

**Детальніше:** Дивіться [tests/README.md](tests/README.md)

### Структура тестів
- `tests/test_auth.py` - Тести аутентифікації (реєстрація, логін, токени)
- `tests/test_todo.py` - Тести Todo API (CRUD операції, права доступу)
- `tests/test_models.py` - Тести моделей (User, Todo, валідація)
- `tests/conftest.py` - Pytest fixtures

## 📡 API Endpoints

### Authentication

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (201):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "created_at": "2026-02-22T10:30:00"
  }
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):** Same as register

#### Refresh Token
```http
POST /api/auth/refresh
Authorization: Bearer {refresh_token}
```

**Response (200):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Todos (Protected Routes)

All todo endpoints require: `Authorization: Bearer {access_token}`

#### Get All Todos
```http
GET /api/todos
Authorization: Bearer {access_token}
```

**Response (200):**
```json
[
  {
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "is_completed": false,
    "user_id": 1,
    "created_at": "2026-02-22T10:30:00"
  }
]
```

#### Create Todo
```http
POST /api/todos
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread"
}
```

**Response (201):** Single todo object

#### Update Todo
```http
PUT /api/todos/1
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "title": "Buy groceries (updated)",
  "is_completed": true
}
```

**Response (200):** Updated todo object

#### Delete Todo
```http
DELETE /api/todos/1
Authorization: Bearer {access_token}
```

**Response (200):**
```json
{
  "message": "Todo deleted successfully"
}
```

## 🔒 Security Features

- ✅ JWT authentication (access + refresh tokens)
- ✅ Password hashing with bcrypt
- ✅ Protected endpoints
- ✅ User ownership validation
- ✅ CORS configured for Vue.js frontend

## 🔌 Vue.js Frontend Integration

### Axios Setup Example

```javascript
// api/client.js
import axios from 'axios';

const apiClient = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
apiClient.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default apiClient;
```

### Usage Example

```javascript
// Register
await apiClient.post('/auth/register', {
  email: 'user@example.com',
  password: 'password123'
});

// Login
const response = await apiClient.post('/auth/login', {
  email: 'user@example.com',
  password: 'password123'
});
localStorage.setItem('access_token', response.data.access_token);

// Get todos
const todos = await apiClient.get('/todos');

// Create todo
await apiClient.post('/todos', {
  title: 'New task',
  description: 'Task description'
});
```

## 🗄️ Database Migrations

```bash
# Create migration after model changes
flask db migrate -m "Description of changes"

# Apply migrations
flask db upgrade

# Rollback
flask db downgrade
```

## 🐳 Docker Ready

Project structure supports Docker. Basic setup:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:create_app()"]
```

## 🛠️ Tech Stack

- **Flask** - Web framework
- **SQLAlchemy** - ORM
- **Flask-Migrate** - Database migrations
- **Flask-JWT-Extended** - JWT authentication
- **Marshmallow** - Schema validation & serialization
- **Flask-CORS** - CORS support
- **bcrypt** - Password hashing
- **PyMySQL** - MySQL driver
- **Gunicorn** - WSGI HTTP server

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production) | development |
| `SECRET_KEY` | Flask secret key | - |
| `JWT_SECRET_KEY` | JWT signing key | - |
| `DATABASE_URL` | Database connection string | sqlite:///todo.db |
| `CORS_ORIGINS` | Allowed CORS origins | http://localhost:5173 |
| `JWT_ACCESS_TOKEN_EXPIRES` | Access token lifetime (seconds) | 3600 |
| `JWT_REFRESH_TOKEN_EXPIRES` | Refresh token lifetime (seconds) | 2592000 |

## 🎯 Error Handling

All errors return JSON:

```json
{
  "error": "Error message",
  "status_code": 400
}
```

**HTTP Status Codes:**
- `400` - Validation error
- `401` - Unauthorized (invalid/missing token)
- `403` - Forbidden (insufficient permissions)
- `404` - Not found
- `409` - Conflict (e.g., email already exists)
- `500` - Internal server error

## 📦 Production Checklist

- [ ] Set strong `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Use production database (MySQL/PostgreSQL)
- [ ] Set `FLASK_ENV=production`
- [ ] Configure proper CORS origins
- [ ] Use HTTPS in production
- [ ] Set up proper logging
- [ ] Configure rate limiting
- [ ] Use environment-specific config files
- [ ] Set up database backups

## 🤝 Contributing

This is a production-ready template. Customize as needed for your specific requirements.

## 📄 License

MIT License - feel free to use for your projects.
