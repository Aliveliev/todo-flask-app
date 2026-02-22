import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authService } from '@/api/services'

function safeParseUser() {
  try {
    const raw = localStorage.getItem('user')
    if (!raw || raw === 'undefined') return null
    return JSON.parse(raw)
  } catch {
    localStorage.removeItem('user')
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref(localStorage.getItem('access_token') || null)
  const refreshToken = ref(localStorage.getItem('refresh_token') || null)
  const user = ref(safeParseUser())

  const isAuthenticated = computed(() => !!accessToken.value)

  function setTokens(access, refresh, userData) {
    accessToken.value = access
    refreshToken.value = refresh
    user.value = userData ?? null

    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
    localStorage.setItem('user', JSON.stringify(userData ?? null))
  }

  function clearTokens() {
    accessToken.value = null
    refreshToken.value = null
    user.value = null

    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
  }

  async function register(email, password) {
    try {
      const data = await authService.register(email, password)
      setTokens(data.access_token, data.refresh_token, data.user)
      return data
    } catch (error) {
      throw error
    }
  }

  async function login(email, password) {
    try {
      const data = await authService.login(email, password)
      setTokens(data.access_token, data.refresh_token, data.user)
      return data
    } catch (error) {
      throw error
    }
  }

  async function refreshAccessToken() {
    try {
      const data = await authService.refresh(refreshToken.value)
      accessToken.value = data.access_token
      localStorage.setItem('access_token', data.access_token)
      return data
    } catch (error) {
      clearTokens()
      throw error
    }
  }

  function logout() {
    clearTokens()
  }

  return {
    accessToken,
    refreshToken,
    user,
    isAuthenticated,
    register,
    login,
    refreshAccessToken,
    logout
  }
})
