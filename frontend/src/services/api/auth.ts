import api from './client'
import type { LoginResponse, User } from '@/types'

export const authService = {
  async login(email: string, password: string): Promise<LoginResponse> {
    const response = await api.post('/auth/login/', { email, password })
    // Backend returns { success, message, data: { access, refresh, user } }
    // We need to return the data object directly
    console.log('🔐 Raw login response:', response.data)
    console.log('🔐 Extracted data:', response.data.data)
    return response.data.data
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
