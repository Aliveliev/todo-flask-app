import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import router from '@/router'

const apiClient = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use(
  (config) => {
    const authStore = useAuthStore()
    if (authStore.accessToken) {
      config.headers.Authorization = `Bearer ${authStore.accessToken}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    const status = error.response?.status
    const isRefreshEndpoint = originalRequest.url?.includes('/auth/refresh')

    // Не робимо retry якщо це сам refresh запит — щоб уникнути loop
    if ((status === 401 || status === 422) && !originalRequest._retry && !isRefreshEndpoint) {
      originalRequest._retry = true

      const authStore = useAuthStore()

      if (authStore.refreshToken) {
        try {
          await authStore.refreshAccessToken()
          // Оновлюємо токен у повторному запиті
          originalRequest.headers.Authorization = `Bearer ${authStore.accessToken}`
          return apiClient(originalRequest)
        } catch (refreshError) {
          authStore.logout()
          router.push('/login')
          return Promise.reject(refreshError)
        }
      }

      authStore.logout()
      router.push('/login')
    }

    return Promise.reject(error)
  }
)

export default apiClient
