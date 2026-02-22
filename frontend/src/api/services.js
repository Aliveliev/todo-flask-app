import axios from 'axios'
import apiClient from './client'

// Окремий instance БЕЗ interceptors — для refresh токену
const rawClient = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: { 'Content-Type': 'application/json' },
})

export const authService = {
  async register(email, password) {
    const response = await apiClient.post('/auth/register', { email, password })
    return response.data
  },

  async login(email, password) {
    const response = await apiClient.post('/auth/login', { email, password })
    return response.data
  },

  async refresh(refreshToken) {
    // Використовуємо rawClient щоб interceptor НЕ перезаписав Authorization
    const response = await rawClient.post('/auth/refresh', null, {
      headers: {
        Authorization: `Bearer ${refreshToken}`
      }
    })
    return response.data
  }
}

export const todoService = {
  async getTodos() {
    const response = await apiClient.get('/todos')
    return response.data
  },

  async createTodo(todo) {
    const response = await apiClient.post('/todos', todo)
    return response.data
  },

  async updateTodo(id, todo) {
    const response = await apiClient.put(`/todos/${id}`, todo)
    return response.data
  },

  async deleteTodo(id) {
    const response = await apiClient.delete(`/todos/${id}`)
    return response.data
  }
}
