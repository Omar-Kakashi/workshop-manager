import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/store/authStore'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Ensure we don't double-slash or double-api
const cleanBaseUrl = (url: string) => {
  if (url.endsWith('/api/v1')) return url
  if (url.endsWith('/')) return `${url}api/v1`
  return `${url}/api/v1`
}

// Create axios instance
export const api = axios.create({
  baseURL: cleanBaseUrl(API_URL),
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token and log requests
api.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // FORCE LOGGING with console.error to ensure visibility
    console.error('👀 REQUEST INTERCEPTOR STARTED:', config.url)
    
    // Check local storage directly first to debug persistence
    const rawStorage = localStorage.getItem('workshop-auth-storage')
    console.error('📦 Raw Storage:', rawStorage ? rawStorage.substring(0, 100) + '...' : 'EMPTY')

    const token = useAuthStore.getState().accessToken
    console.error('🔒 Zustand Token:', token ? `Found (${token.substring(0, 20)}...)` : 'NULL/UNDEFINED')
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
      console.error('✅ Header Set:', config.headers.Authorization)
    } else {
        console.error('❌ NO TOKEN - Sending unauthenticated request')
    }
    
    return config
  },
  (error) => {
    console.error('📤 Request Error:', error)
    return Promise.reject(error)
  }
)

// Response interceptor for token refresh and logging
api.interceptors.response.use(
  (response) => {
    console.log(`📥 API Response: ${response.status} ${response.config.url}`, response.data)
    return response
  },
  async (error: AxiosError) => {
    console.error(`📥 API Error: ${error.response?.status} ${error.config?.url}`, error.response?.data)
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }
    
    // If 401 and not already retrying, try to refresh token
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      const refreshToken = useAuthStore.getState().refreshToken
      if (refreshToken) {
        try {
          const response = await axios.post(`${API_URL}/api/v1/auth/refresh/`, {
            refresh: refreshToken,
          })
          
          const { access } = response.data
          useAuthStore.getState().setTokens(access, refreshToken)
          
          originalRequest.headers.Authorization = `Bearer ${access}`
          return api(originalRequest)
        } catch (refreshError) {
          // Refresh failed, logout user
          useAuthStore.getState().logout()
          window.location.href = '/login'
          return Promise.reject(refreshError)
        }
      }
    }
    
    return Promise.reject(error)
  }
)

export default api
