import api from './client'
import type { 
  Vehicle, 
  VehiclePhoto, 
  DamageMarker, 
  VehicleDocument, 
  VinDecodeResult,
  PaginatedResponse 
} from '@/types'

export interface VehicleFilters {
  search?: string
  customer?: string
  make?: string
  is_active?: boolean
  page?: number
  page_size?: number
}

export const vehicleService = {
  // List vehicles with filters
  list: async (filters?: VehicleFilters): Promise<PaginatedResponse<Vehicle>> => {
    const response = await api.get('/vehicles/vehicles/', { params: filters })
    return response.data
  },

  // Get single vehicle
  get: async (id: string): Promise<Vehicle> => {
    const response = await api.get(`/vehicles/vehicles/${id}/`)
    return response.data
  },

  // Create vehicle
  create: async (data: Partial<Vehicle>): Promise<Vehicle> => {
    const response = await api.post('/vehicles/vehicles/', data)
    return response.data
  },

  // Update vehicle
  update: async (id: string, data: Partial<Vehicle>): Promise<Vehicle> => {
    const response = await api.patch(`/vehicles/vehicles/${id}/`, data)
    return response.data
  },

  // Delete vehicle
  delete: async (id: string): Promise<void> => {
    await api.delete(`/vehicles/vehicles/${id}/`)
  },

  // Search vehicles by plate or VIN
  search: async (query: string): Promise<Vehicle[]> => {
    const response = await api.get('/vehicles/vehicles/search/', { params: { q: query } })
    return response.data
  },

  // Decode VIN
  decodeVin: async (vin: string): Promise<VinDecodeResult> => {
    const response = await api.post('/vehicles/vehicles/decode_vin/', { vin })
    return response.data
  },

  // Get service history
  getServiceHistory: async (id: string): Promise<{ jobs: unknown[] }> => {
    const response = await api.get(`/vehicles/vehicles/${id}/service_history/`)
    return response.data
  },

  // Photos
  photos: {
    list: async (vehicleId: string): Promise<VehiclePhoto[]> => {
      const response = await api.get(`/vehicles/vehicles/${vehicleId}/photos/`)
      return response.data
    },

    upload: async (vehicleId: string, file: File, data: Partial<VehiclePhoto>): Promise<VehiclePhoto> => {
      const formData = new FormData()
      formData.append('image', file)
      Object.entries(data).forEach(([key, value]) => {
        if (value) formData.append(key, value.toString())
      })
      const response = await api.post(`/vehicles/photos/`, { ...formData, vehicle: vehicleId }, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return response.data
    },

    delete: async (photoId: string): Promise<void> => {
      await api.delete(`/vehicles/photos/${photoId}/`)
    },
  },

  // Damage markers
  damageMarkers: {
    list: async (vehicleId: string): Promise<DamageMarker[]> => {
      const response = await api.get(`/vehicles/vehicles/${vehicleId}/damage_markers/`)
      return response.data
    },

    create: async (vehicleId: string, data: Partial<DamageMarker>): Promise<DamageMarker> => {
      const response = await api.post(`/vehicles/damage-markers/`, { ...data, vehicle: vehicleId })
      return response.data
    },

    update: async (markerId: string, data: Partial<DamageMarker>): Promise<DamageMarker> => {
      const response = await api.patch(`/vehicles/damage-markers/${markerId}/`, data)
      return response.data
    },

    delete: async (markerId: string): Promise<void> => {
      await api.delete(`/vehicles/damage-markers/${markerId}/`)
    },

    markRepaired: async (markerId: string, jobId: string): Promise<DamageMarker> => {
      const response = await api.post(`/vehicles/damage-markers/${markerId}/mark_repaired/`, { job_id: jobId })
      return response.data
    },
  },

  // Documents
  documents: {
    list: async (vehicleId: string): Promise<VehicleDocument[]> => {
      const response = await api.get(`/vehicles/vehicles/${vehicleId}/documents/`)
      return response.data
    },

    upload: async (vehicleId: string, file: File, data: Partial<VehicleDocument>): Promise<VehicleDocument> => {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('vehicle', vehicleId)
      Object.entries(data).forEach(([key, value]) => {
        if (value) formData.append(key, value.toString())
      })
      const response = await api.post(`/vehicles/documents/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      return response.data
    },

    delete: async (documentId: string): Promise<void> => {
      await api.delete(`/vehicles/documents/${documentId}/`)
    },
  },
}
