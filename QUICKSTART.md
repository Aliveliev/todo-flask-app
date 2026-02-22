# 🚀 Швидкий старт

## Backend (Flask)

```bash
cd backend

# Встановити залежності (без venv)
pip3 install -r requirements.txt

# Створити базу даних (3 кроки)
python3 -m flask db init                            # Крок 1: Створює папку migrations/ (якщо ще не існує)
python3 -m flask db migrate -m "Initial migration"  # Крок 2: Генерує файл міграції в migrations/versions/
python3 -m flask db upgrade                         # Крок 3: Створює instance/todo.db (саму базу даних!)

# Запустити сервер (порт 5000)
python3 run.py

# Якщо порт 5000 зайнятий, відкрийте run.py та змініть порт
```

## Frontend (Vue.js)

```bash
cd frontend

# Встановити залежності
npm install

# Запустити dev сервер (порт 5173)
npm run dev
```

## Відкрийте браузер

http://localhost:5173

## 📁 Де що створюється?

**Backend структура після ініціалізації:**
```
backend/
├── migrations/          ← Створюється командою "flask db init"
│   ├── alembic.ini
│   ├── env.py
│   └── versions/        ← Міграції створюються тут ("flask db migrate")
├── instance/
│   └── todo.db         ← База даних SQLite створюється тут ("flask db upgrade")
├── app/
└── run.py
```

**Важливо:**
- `flask db init` - створює папку `migrations/` з конфігурацією Alembic (тільки 1 раз!)
- `flask db migrate` - аналізує моделі та створює файл міграції в `migrations/versions/`
- `flask db upgrade` - ✅ **ОСЬ ТУТ створюється `instance/todo.db`** (сама база даних з таблицями)

## Тест API

### Автоматичні тести (Pytest)
```bash
cd backend

# Встановити залежності для тестів
pip3 install pytest pytest-cov pytest-flask

# Запустити всі тести
pytest

# Запустити з coverage
pytest --cov=app --cov-report=html

# Переглянути coverage report
open htmlcov/index.html
```

### Швидке ручне тестування
```bash
cd backend
python3 test_api.py
```

## Проблеми?

### Порт 5000 зайнятий
- macOS: Вимкніть AirPlay Receiver в System Settings
- Або змініть порт в `run.py`: `app.run(host='0.0.0.0', port=5001)`
- І в `frontend/src/api/client.js`: `baseURL: 'http://localhost:5001/api'`

### CORS помилки
- Переконайтесь, що backend запущений
- Перевірте консоль backend на помилки

### База даних помилки

**Якщо бачите помилку "Can't locate revision" або "Directory migrations already exists":**

```bash
cd backend

# Видалити старі міграції та базу даних
rm -rf migrations instance/todo.db

# Створити все заново (3 кроки)
python3 -m flask db init
python3 -m flask db migrate -m "Initial migration"
python3 -m flask db upgrade

# Перевірити, що todo.db створена
ls -la instance/
```

**Примітка:** Це видалить всі дані! У production використовуйте версійовані міграції.
