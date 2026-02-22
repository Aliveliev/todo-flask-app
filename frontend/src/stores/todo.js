import { defineStore } from 'pinia'
import { ref } from 'vue'
import { todoService } from '@/api/services'

export const useTodoStore = defineStore('todo', () => {
  const todos = ref([])
  const loading = ref(false)
  const error = ref(null)

  async function fetchTodos() {
    loading.value = true
    error.value = null
    try {
      todos.value = await todoService.getTodos()
    } catch (err) {
      error.value = err.response?.data?.error || 'Failed to fetch todos'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function createTodo(todo) {
    loading.value = true
    error.value = null
    try {
      const newTodo = await todoService.createTodo(todo)
      todos.value.unshift(newTodo)
      return newTodo
    } catch (err) {
      error.value = err.response?.data?.error || 'Failed to create todo'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function updateTodo(id, updates) {
    loading.value = true
    error.value = null
    try {
      const updatedTodo = await todoService.updateTodo(id, updates)
      const index = todos.value.findIndex(t => t.id === id)
      if (index !== -1) {
        todos.value[index] = updatedTodo
      }
      return updatedTodo
    } catch (err) {
      error.value = err.response?.data?.error || 'Failed to update todo'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function deleteTodo(id) {
    loading.value = true
    error.value = null
    try {
      await todoService.deleteTodo(id)
      todos.value = todos.value.filter(t => t.id !== id)
    } catch (err) {
      error.value = err.response?.data?.error || 'Failed to delete todo'
      throw err
    } finally {
      loading.value = false
    }
  }

  function clearTodos() {
    todos.value = []
    error.value = null
  }

  return {
    todos,
    loading,
    error,
    fetchTodos,
    createTodo,
    updateTodo,
    deleteTodo,
    clearTodos
  }
})
