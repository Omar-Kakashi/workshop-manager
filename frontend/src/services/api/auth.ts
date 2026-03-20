import api from './client'
import type { LoginResponse, User } from '@/types'

export const authService = {
  async login(email: string, password: string): Promise<LoginResponse> {
    const response = await api.post('/auth/login/', { email, password })
    // Backend returns { success, message, data: { access, refresh, user } }
    // We need to return the data object directly
    console.error('🔐 Raw login response data:', response.data)
    
    if (response.data && response.data.data) {
        console.error('🔐 Extracted data keys:', Object.keys(response.data.data))
        return response.data.data
    }
    
    console.error('❌ UNEXPECTED RESPONSE STRUCTURE:', response.data)
    throw new Error('Invalid login response structure')
  },

  async register(data: {
    email: string
    password: string
    first_name: string
    last_name: string
  }): Promise<LoginResponse> {
    const response = await api.post('/auth/register/', data)
    return response.data
  },

  async logout(): Promise<void> {
    await api.post('/auth/logout/')
  },

  async refreshToken(refresh: string): Promise<{ access: string }> {
    const response = await api.post('/auth/refresh/', { refresh })
    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get('/users/me/')
    return response.data
  },

  async updateProfile(data: Partial<User>): Promise<User> {
    const response = await api.patch('/users/me/', data)
    return response.data
  },

  async changePassword(data: {
    current_password: string
    new_password: string
  }): Promise<void> {
    await api.post('/auth/change-password/', data)
  },

  async requestPasswordReset(email: string): Promise<void> {
    await api.post('/auth/password-reset/', { email })
  },

  async resetPassword(data: {
    token: string
    password: string
  }): Promise<void> {
    await api.post('/auth/password-reset/confirm/', data)
  },
}
