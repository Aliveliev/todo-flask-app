<template>
  <div class="todos-container">
    <header class="todos-header">
      <div class="header-content">
        <h1>📝 Мої Завдання</h1>
        <div class="user-info">
          <span>{{ authStore.user?.email }}</span>
          <button @click="handleLogout" class="btn-logout">Вийти</button>
        </div>
      </div>
    </header>

    <div class="todos-content">
      <div class="todo-form-card">
        <form @submit.prevent="handleCreateTodo">
          <div class="form-row">
            <input
              v-model="newTodo.title"
              type="text"
              placeholder="Додати нове завдання..."
              required
            />
            <input
              v-model="newTodo.description"
              type="text"
              placeholder="Опис (необов'язково)"
            />
            <button type="submit" class="btn-add" :disabled="todoStore.loading">
              {{ todoStore.loading ? '...' : 'Додати' }}
            </button>
          </div>
        </form>
      </div>

      <div v-if="todoStore.error" class="error-banner">
        {{ todoStore.error }}
      </div>

      <div v-if="todoStore.loading && todos.length === 0" class="loading">
        Завантаження...
      </div>

      <div v-else-if="todos.length === 0" class="empty-state">
        <p>🎉 Немає завдань! Додайте перше завдання.</p>
      </div>

      <div v-else class="todos-list">
        <div
          v-for="todo in todos"
          :key="todo.id"
          class="todo-item"
          :class="{ completed: todo.is_completed }"
        >
          <div class="todo-checkbox">
            <input
              type="checkbox"
              :checked="todo.is_completed"
              @change="toggleTodo(todo)"
            />
          </div>
          <div class="todo-content">
            <h3>{{ todo.title }}</h3>
            <p v-if="todo.description">{{ todo.description }}</p>
            <span class="todo-date">{{ formatDate(todo.created_at) }}</span>
          </div>
          <button @click="deleteTodo(todo.id)" class="btn-delete">🗑️</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useTodoStore } from '@/stores/todo'

const router = useRouter()
const authStore = useAuthStore()
const todoStore = useTodoStore()

const newTodo = ref({
  title: '',
  description: ''
})

const todos = computed(() => todoStore.todos)

onMounted(async () => {
  await todoStore.fetchTodos()
})

const handleCreateTodo = async () => {
  if (!newTodo.value.title.trim()) return

  try {
    await todoStore.createTodo({
      title: newTodo.value.title,
      description: newTodo.value.description || null
    })
    newTodo.value.title = ''
    newTodo.value.description = ''
  } catch (error) {
    console.error('Failed to create todo:', error)
  }
}

const toggleTodo = async (todo) => {
  try {
    await todoStore.updateTodo(todo.id, {
      is_completed: !todo.is_completed
    })
  } catch (error) {
    console.error('Failed to toggle todo:', error)
  }
}

const deleteTodo = async (id) => {
  if (!confirm('Видалити це завдання?')) return

  try {
    await todoStore.deleteTodo(id)
  } catch (error) {
    console.error('Failed to delete todo:', error)
  }
}

const handleLogout = () => {
  authStore.logout()
  todoStore.clearTodos()
  router.push('/login')
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('uk-UA', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}
</script>

<style scoped>
.todos-container {
  min-height: 100vh;
  padding-bottom: 40px;
}

.todos-header {
  background: white;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  padding: 20px;
}

.header-content {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: #666;
}

.btn-logout {
  padding: 8px 16px;
  background: #f44336;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-logout:hover {
  background: #d32f2f;
}

.todos-content {
  max-width: 900px;
  margin: 30px auto;
  padding: 0 20px;
}

.todo-form-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  margin-bottom: 24px;
}

.form-row {
  display: flex;
  gap: 12px;
}

.form-row input {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.form-row input:focus {
  outline: none;
  border-color: #667eea;
}

.btn-add {
  padding: 12px 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s;
  white-space: nowrap;
}

.btn-add:hover:not(:disabled) {
  transform: translateY(-2px);
}

.btn-add:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error-banner {
  background: #fee;
  color: #c33;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 24px;
  text-align: center;
}

.loading,
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: white;
  font-size: 18px;
}

.todos-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.todo-item {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: flex-start;
  gap: 16px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.todo-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
}

.todo-item.completed {
  opacity: 0.6;
}

.todo-item.completed .todo-content h3,
.todo-item.completed .todo-content p {
  text-decoration: line-through;
}

.todo-checkbox input[type="checkbox"] {
  width: 20px;
  height: 20px;
  cursor: pointer;
  margin-top: 4px;
}

.todo-content {
  flex: 1;
}

.todo-content h3 {
  margin: 0 0 8px;
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.todo-content p {
  margin: 0 0 8px;
  font-size: 14px;
  color: #666;
}

.todo-date {
  font-size: 12px;
  color: #999;
}

.btn-delete {
  padding: 8px 12px;
  background: transparent;
  border: none;
  font-size: 20px;
  cursor: pointer;
  transition: transform 0.2s;
}

.btn-delete:hover {
  transform: scale(1.2);
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }

  .form-row {
    flex-direction: column;
  }

  .btn-add {
    width: 100%;
  }
}
</style>
