# 🧪 Тести

## Структура тестів

```
tests/
├── __init__.py
├── conftest.py          # Pytest fixtures
├── test_auth.py         # Тести аутентифікації
├── test_todo.py         # Тести todo API
└── test_models.py       # Тести моделей
```

## Встановлення залежностей

```bash
cd backend
pip3 install -r requirements.txt
```

## Запуск тестів

### Запустити всі тести
```bash
pytest
```

### Запустити з coverage
```bash
pytest --cov=app --cov-report=html
```

### Запустити конкретний файл
```bash
pytest tests/test_auth.py
```

### Запустити конкретний тест
```bash
pytest tests/test_auth.py::TestAuthRegistration::test_register_success
```

### Запустити з детальним виводом
```bash
pytest -v
```

### Запустити тільки невдалі тести
```bash
pytest --lf
```

## Типи тестів

### 1. Тести аутентифікації (`test_auth.py`)
- ✅ Реєстрація користувачів
- ✅ Логін з валідними/невалідними даними
- ✅ Оновлення токенів
- ✅ Отримання інформації про користувача
- ✅ Перевірка авторизації

### 2. Тести Todo API (`test_todo.py`)
- ✅ Отримання списку todo
- ✅ Створення нових todo
- ✅ Оновлення існуючих todo
- ✅ Видалення todo
- ✅ Перевірка прав доступу (можна редагувати тільки свої todo)

### 3. Тести моделей (`test_models.py`)
- ✅ Створення користувачів
- ✅ Хешування паролів
- ✅ Унікальність email
- ✅ Створення todo
- ✅ Зв'язки між моделями
- ✅ Автоматичні timestamps

## Fixtures (conftest.py)

- `app` - Flask застосунок для тестів
- `client` - Тестовий клієнт
- `db_session` - Сесія бази даних
- `test_user` - Тестовий користувач
- `auth_headers` - Заголовки з токеном авторизації
- `test_todo` - Тестовий todo

## Coverage Report

Після запуску тестів з `--cov`, відкрийте:
```bash
open htmlcov/index.html  # macOS
```

## Ручне тестування API

Для швидкого ручного тестування API:
```bash
python3 test_api.py
```

Це тестує всі основні endpoint'и та показує результати.

## CI/CD

Додайте до GitHub Actions:
```yaml
- name: Run tests
  run: |
    cd backend
    pytest --cov=app --cov-report=xml

- name: Upload coverage
  uses: codecov/codecov-action@v3
  with:
    files: ./backend/coverage.xml
```

## Troubleshooting

### Помилка "Import pytest could not be resolved"
```bash
pip3 install pytest pytest-cov pytest-flask
```

### База даних заблокована
```bash
rm -rf instance/todo.db
python3 -m flask db upgrade
```

### Тести падають з помилками авторизації
Перевірте, що в `app/config.py` є `TestingConfig` з `JWT_SECRET_KEY`.
