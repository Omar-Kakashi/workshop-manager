import api from './client'
import type { Customer, CustomerNote, CustomerDocument, PaginatedResponse } from '@/types'

export interface CustomerFilters {
  search?: string
  customer_type?: 'individual' | 'company'
  is_active?: boolean
  is_blacklisted?: boolean
  page?: number
  page_size?: number
}

export const customerService = {
  // List customers with filters
  list: async (filters?: CustomerFilters): Promise<PaginatedResponse<Customer>> => {
    const response = await api.get('/customers/customers/', { params: filters })
    return response.data
  },

  // Get single customer
  get: async (id: string): Promise<Customer> => {
    const response = await api.get(`/customers/customers/${id}/`)
    return response.data
  },

  // Create customer
  create: async (data: Partial<Customer>): Promise<Customer> => {
    const response = await api.post('/customers/customers/', data)
    return response.data
  },

  // Update customer
  update: async (id: string, data: Partial<Customer>): Promise<Customer> => {
    const response = await api.patch(`/customers/customers/${id}/`, data)
    return response.data
  },

  // Delete customer
  delete: async (id: string): Promise<void> => {
    await api.delete(`/customers/customers/${id}/`)
  },

  // Search customers by phone or name
  search: async (query: string): Promise<Customer[]> => {
    const response = await api.get('/customers/customers/search/', { params: { q: query } })
    return response.data
  },

  // Toggle blacklist status
  toggleBlacklist: async (id: string, reason?: string): Promise<Customer> => {
    const response = await api.post(`/customers/customers/${id}/toggle_blacklist/`, { reason })
    return response.data
  },

  // Get customer statistics
  getStats: async (id: string): Promise<{ total_jobs: number; total_spent: number; last_visit?: string }> => {
    const response = await api.get(`/customers/customers/${id}/stats/`)
    return response.data
  },

  // Notes
  notes: {
    list: async (customerId: string): Promise<CustomerNote[]> => {
      const response = await api.get(`/customers/customers/${customerId}/notes/`)
      return response.data
    },

    create: async (customerId: string, data: Partial<CustomerNote>): Promise<CustomerNote> => {
      const response = await api.post(`/customers/customers/${customerId}/notes/`, data)
      return response.data
    },

    update: async (noteId: string, data: Partial<CustomerNote>): Promise<CustomerNote> => {
      const response = await api.patch(`/customers/notes/${noteId}/`, data)
      return response.data
    },

    delete: async (noteId: string): Promise<void> => {
      await api.delete(`/customers/notes/${noteId}/`)
    },

    togglePin: async (noteId: string): Promise<CustomerNote> => {
      const response = await api.post(`/customers/notes/${noteId}/toggle_pin/`)
      return response.data
    },
  },

  // Documents
  documents: {
    list: async (customerId: string): Promise<CustomerDocument[]> => {
      const response = await api.get(`/customers/customers/${customerId}/documents/`)
      return response.data
    },

    upload: async (customerId: string, file: File, data: Partial<CustomerDocument>): Promise<CustomerDocument> => {
      const formData = new FormData()
      formData.append('file', file)
      Object.entries(data).forEach(([key, value]) => {
        if (value) formData.append(key, value.toString())
      })
      const response = await api.post(`/customers/customers/${customerId}/documents/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return response.data
    },

    delete: async (documentId: string): Promise<void> => {
      await api.delete(`/customers/documents/${documentId}/`)
    },
  },
}
