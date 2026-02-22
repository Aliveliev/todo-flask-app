#!/bin/bash

echo "🚀 Запуск Shelving System..."
echo ""

# Кольори для виводу
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Запуск Backend
echo -e "${BLUE}📦 Запуск Backend (Flask)...${NC}"
cd backend
/usr/local/bin/python run.py &
BACKEND_PID=$!
cd ..
sleep 2

# Запуск Frontend
echo -e "${BLUE}🎨 Запуск Frontend (Vue)...${NC}"
cd frontend
/usr/local/bin/npm run dev &
FRONTEND_PID=$!
cd ..

# Функція для зупинки всіх процесів
cleanup() {
    echo ""
    echo "🛑 Зупинка сервісів..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ Всі сервіси зупинено"
    exit 0
}

# Перехоплення Ctrl+C
trap cleanup INT

# Очікування
wait