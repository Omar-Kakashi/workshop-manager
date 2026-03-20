import api from './client'
import type { 
  JobCard, 
  JobServiceLine,
  JobAssignment,
  BayAssignment,
  TimeEntry,
  Quote, 
  QuoteItem,
  Inspection,
  InspectionTemplate,
  QCCheck,
  QCTemplate,
  DeliveryChecklist,
  Bay,
  BayType,
  ServiceCategory,
  ServiceType,
  Appointment,
  TimeSlot,
  GanttDashboardData,
  DashboardKPIs,
  PaginatedResponse,
  JobStatus,
  JobPriority,
} from '@/types'

// ============================================================
// JOB CARDS
// ============================================================

export interface JobFilters {
  search?: string
  status?: JobStatus
  priority?: JobPriority
  department?: 'receipt' | 'workshop' | 'qc'
  customer?: string
  vehicle?: string
  technician?: string
  date_from?: string
  date_to?: string
  page?: number
  page_size?: number
}

export const jobService = {
  list: async (filters?: JobFilters): Promise<PaginatedResponse<JobCard>> => {
    const response = await api.get('/operations/jobs/', { params: filters })
    return response.data
  },

  get: async (id: string): Promise<JobCard> => {
    const response = await api.get(`/operations/jobs/${id}/`)
    return response.data
  },

  create: async (data: Partial<JobCard>): Promise<JobCard> => {
    const response = await api.post('/operations/jobs/', data)
    return response.data
  },

  update: async (id: string, data: Partial<JobCard>): Promise<JobCard> => {
    const response = await api.patch(`/operations/jobs/${id}/`, data)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/operations/jobs/${id}/`)
  },

  // Status transitions
  updateStatus: async (id: string, status: JobStatus, notes?: string): Promise<JobCard> => {
    const response = await api.post(`/operations/jobs/${id}/update_status/`, { status, notes })
    return response.data
  },

  // Technician assignment
  assignTechnician: async (id: string, technicianId: string, serviceLineId?: string): Promise<JobAssignment> => {
    const response = await api.post(`/operations/jobs/${id}/assign_technician/`, { 
      technician_id: technicianId,
      service_line_id: serviceLineId,
    })
    return response.data
  },

  unassignTechnician: async (id: string, assignmentId: string): Promise<void> => {
    await api.post(`/operations/jobs/${id}/unassign_technician/`, { assignment_id: assignmentId })
  },

  // Bay assignment
  assignBay: async (id: string, bayId: string, startTime?: string): Promise<BayAssignment> => {
    const response = await api.post(`/operations/jobs/${id}/assign_bay/`, { 
      bay_id: bayId,
      start_time: startTime 
    })
    return response.data
  },

  releaseBay: async (id: string): Promise<void> => {
    await api.post(`/operations/jobs/${id}/release_bay/`)
  },

  // Time tracking
  clockIn: async (id: string, technicianId: string, serviceLineId?: string): Promise<TimeEntry> => {
    const response = await api.post(`/operations/jobs/${id}/clock_in/`, {
      technician_id: technicianId,
      service_line_id: serviceLineId,
    })
    return response.data
  },

  clockOut: async (id: string, timeEntryId: string, notes?: string): Promise<TimeEntry> => {
    const response = await api.post(`/operations/jobs/${id}/clock_out/`, {
      time_entry_id: timeEntryId,
      notes,
    })
    return response.data
  },

  pauseWork: async (id: string, timeEntryId: string, reason: string): Promise<TimeEntry> => {
    const response = await api.post(`/operations/jobs/${id}/pause_work/`, {
      time_entry_id: timeEntryId,
      reason,
    })
    return response.data
  },

  // Get job timeline/history
  getHistory: async (id: string): Promise<{ status_history: unknown[]; time_entries: TimeEntry[] }> => {
    const response = await api.get(`/operations/jobs/${id}/history/`)
    return response.data
  },

  // Service lines
  serviceLines: {
    list: async (jobId: string): Promise<JobServiceLine[]> => {
      const response = await api.get(`/operations/jobs/${jobId}/service_lines/`)
      return response.data
    },

    create: async (jobId: string, data: Partial<JobServiceLine>): Promise<JobServiceLine> => {
      const response = await api.post(`/operations/service-lines/`, { ...data, job: jobId })
      return response.data
    },

    update: async (lineId: string, data: Partial<JobServiceLine>): Promise<JobServiceLine> => {
      const response = await api.patch(`/operations/service-lines/${lineId}/`, data)
      return response.data
    },

    delete: async (lineId: string): Promise<void> => {
      await api.delete(`/operations/service-lines/${lineId}/`)
    },
  },
}

// ============================================================
// QUOTES
// ============================================================

export const quoteService = {
  list: async (filters?: { job?: string; status?: string }): Promise<PaginatedResponse<Quote>> => {
    const response = await api.get('/operations/quotes/', { params: filters })
    return response.data
  },

  get: async (id: string): Promise<Quote> => {
    const response = await api.get(`/operations/quotes/${id}/`)
    return response.data
  },

  create: async (data: Partial<Quote>): Promise<Quote> => {
    const response = await api.post('/operations/quotes/', data)
    return response.data
  },

  update: async (id: string, data: Partial<Quote>): Promise<Quote> => {
    const response = await api.patch(`/operations/quotes/${id}/`, data)
    return response.data
  },

  delete: async (id: string): Promise<void> => {
    await api.delete(`/operations/quotes/${id}/`)
  },

  // Send to customer
  send: async (id: string, method: 'email' | 'whatsapp' | 'sms'): Promise<{ success: boolean; message: string }> => {
    const response = await api.post(`/operations/quotes/${id}/send/`, { method })
    return response.data
  },

  // Customer approval actions (used via approval link)
  approve: async (token: string, approvedItems?: string[]): Promise<Quote> => {
    const response = await api.post(`/operations/quotes/approve/`, { token, approved_items: approvedItems })
    return response.data
  },

  reject: async (token: string, reason: string): Promise<Quote> => {
    const response = await api.post(`/operations/quotes/reject/`, { token, reason })
    return response.data
  },

  // Create supplementary quote
  createSupplementary: async (jobId: string, reason: string, items: Partial<QuoteItem>[]): Promise<Quote> => {
    const response = await api.post('/operations/quotes/', {
      job: jobId,
      is_supplementary: true,
      supplementary_reason: reason,
      items,
    })
    return response.data
  },

  // Create revision
  createRevision: async (quoteId: string): Promise<Quote> => {
    const response = await api.post(`/operations/quotes/${quoteId}/create_revision/`)
    return response.data
  },

  // Quote items
  items: {
    create: async (quoteId: string, data: Partial<QuoteItem>): Promise<QuoteItem> => {
      const response = await api.post(`/operations/quote-items/`, { ...data, quote: quoteId })
      return response.data
    },

    update: async (itemId: string, data: Partial<QuoteItem>): Promise<QuoteItem> => {
      const response = await api.patch(`/operations/quote-items/${itemId}/`, data)
      return response.data
    },

    delete: async (itemId: string): Promise<void> => {
      await api.delete(`/operations/quote-items/${itemId}/`)
    },
  },

  // Generate PDF
  generatePdf: async (id: string): Promise<Blob> => {
    const response = await api.get(`/operations/quotes/${id}/pdf/`, { responseType: 'blob' })
    return response.data
  },
}

// ============================================================
// INSPECTIONS
// ============================================================

export const inspectionService = {
  templates: {
    list: async (): Promise<InspectionTemplate[]> => {
      const response = await api.get('/operations/inspection-templates/')
      return response.data
    },

    get: async (id: string): Promise<InspectionTemplate> => {
      const response = await api.get(`/operations/inspection-templates/${id}/`)
      return response.data
    },
  },

  list: async (jobId?: string): Promise<Inspection[]> => {
    const response = await api.get('/operations/inspections/', { params: { job: jobId } })
    return response.data
  },

  get: async (id: string): Promise<Inspection> => {
    const response = await api.get(`/operations/inspections/${id}/`)
    return response.data
  },

  update: async (id: string, data: Partial<Inspection>): Promise<Inspection> => {
    const response = await api.patch(`/operations/inspections/${id}/`, data)
    return response.data
  },

  createFull: async (data: {
    job_card?: number | null
    template?: number | null
    inspection_type: 'pre' | 'post' | 'qc'
    findings?: string
    recommendations?: string
    results?: unknown[]
  }): Promise<Inspection> => {
    const response = await api.post('/operations/inspections/', data)
    return response.data
  },

  create: async (jobId: string, templateId: string, inspectionType: 'pre' | 'post' | 'qc'): Promise<Inspection> => {
    const response = await api.post('/operations/inspections/', {
      job: jobId,
      template: templateId,
      inspection_type: inspectionType,
    })
    return response.data
  },

  start: async (id: string): Promise<Inspection> => {
    const response = await api.post(`/operations/inspections/${id}/start/`)
    return response.data
  },

  complete: async (id: string, results: unknown[], recommendations?: string): Promise<Inspection> => {
    const response = await api.post(`/operations/inspections/${id}/complete/`, {
      results,
      recommendations,
    })
    return response.data
  },

  // Upload inspection photo
  uploadPhoto: async (inspectionId: string, file: File, itemId?: string, description?: string): Promise<void> => {
    const formData = new FormData()
    formData.append('image', file)
    formData.append('inspection', inspectionId)
    if (itemId) formData.append('item', itemId)
    if (description) formData.append('description', description)
    await api.post('/operations/inspection-photos/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  // Generate quote from inspection findings
  generateQuote: async (id: string): Promise<Quote> => {
    const response = await api.post(`/operations/inspections/${id}/generate_quote/`)
    return response.data
  },
}

// ============================================================
// QUALITY CONTROL
// ============================================================

export const qcService = {
  templates: {
    list: async (): Promise<QCTemplate[]> => {
      const response = await api.get('/operations/qc-templates/')
      return response.data
    },
  },

  list: async (jobId?: string): Promise<QCCheck[]> => {
    const response = await api.get('/operations/qc-checks/', { params: { job: jobId } })
    return response.data
  },

  get: async (id: string): Promise<QCCheck> => {
    const response = await api.get(`/operations/qc-checks/${id}/`)
    return response.data
  },

  create: async (jobId: string, templateId: string): Promise<QCCheck> => {
    const response = await api.post('/operations/qc-checks/', {
      job: jobId,
      template: templateId,
    })
    return response.data
  },

  start: async (id: string): Promise<QCCheck> => {
    const response = await api.post(`/operations/qc-checks/${id}/start/`)
    return response.data
  },

  complete: async (id: string, results: unknown[], passed: boolean, notes?: string): Promise<QCCheck> => {
    const response = await api.post(`/operations/qc-checks/${id}/complete/`, {
      results,
      passed,
      notes,
    })
    return response.data
  },

  fail: async (id: string, reason: string): Promise<QCCheck> => {
    const response = await api.post(`/operations/qc-checks/${id}/fail/`, { reason })
    return response.data
  },

  // Delivery checklist
  deliveryChecklist: {
    get: async (jobId: string): Promise<DeliveryChecklist | null> => {
      const response = await api.get(`/operations/jobs/${jobId}/delivery_checklist/`)
      return response.data
    },

    save: async (jobId: string, data: Partial<DeliveryChecklist>): Promise<DeliveryChecklist> => {
      const response = await api.post(`/operations/delivery-checklists/`, { ...data, job: jobId })
      return response.data
    },

    complete: async (id: string): Promise<DeliveryChecklist> => {
      const response = await api.post(`/operations/delivery-checklists/${id}/complete/`)
      return response.data
    },
  },
}

// ============================================================
// BAYS
// ============================================================

export const bayService = {
  types: {
    list: async (): Promise<PaginatedResponse<BayType>> => {
      const response = await api.get('/operations/bay-types/')
      return response.data
    },
  },

  list: async (): Promise<PaginatedResponse<Bay>> => {
    const response = await api.get('/operations/bays/')
    return response.data
  },

  get: async (id: string): Promise<Bay> => {
    const response = await api.get(`/operations/bays/${id}/`)
    return response.data
  },

  create: async (data: Partial<Bay>): Promise<Bay> => {
    const response = await api.post('/operations/bays/', data)
    return response.data
  },

  update: async (id: string, data: Partial<Bay>): Promise<Bay> => {
    const response = await api.patch(`/operations/bays/${id}/`, data)
    return response.data
  },

  setStatus: async (id: string, status: 'available' | 'maintenance', reason?: string): Promise<Bay> => {
    const response = await api.post(`/operations/bays/${id}/set_status/`, { status, reason })
    return response.data
  },
}

// ============================================================
// SERVICE TYPES
// ============================================================

export const serviceTypeService = {
  categories: {
    list: async (): Promise<ServiceCategory[]> => {
      const response = await api.get('/operations/service-categories/')
      return response.data
    },
  },

  list: async (categoryId?: string): Promise<PaginatedResponse<ServiceType>> => {
    const response = await api.get('/operations/service-types/', { params: { category: categoryId } })
    return response.data
  },

  get: async (id: string): Promise<ServiceType> => {
    const response = await api.get(`/operations/service-types/${id}/`)
    return response.data
  },
}

// ============================================================
// APPOINTMENTS
// ============================================================

export const appointmentService = {
  timeSlots: {
    list: async (): Promise<TimeSlot[]> => {
      const response = await api.get('/operations/time-slots/')
      return response.data
    },

    getAvailable: async (date: string): Promise<{ time: string; available: number }[]> => {
      const response = await api.get('/operations/time-slots/available/', { params: { date } })
      return response.data
    },
  },

  list: async (filters?: { date?: string; status?: string; customer?: string }): Promise<PaginatedResponse<Appointment>> => {
    const response = await api.get('/operations/appointments/', { params: filters })
    return response.data
  },

  get: async (id: string): Promise<Appointment> => {
    const response = await api.get(`/operations/appointments/${id}/`)
    return response.data
  },

  create: async (data: Partial<Appointment>): Promise<Appointment> => {
    const response = await api.post('/operations/appointments/', data)
    return response.data
  },

  update: async (id: string, data: Partial<Appointment>): Promise<Appointment> => {
    const response = await api.patch(`/operations/appointments/${id}/`, data)
    return response.data
  },

  cancel: async (id: string, reason?: string): Promise<Appointment> => {
    const response = await api.post(`/operations/appointments/${id}/cancel/`, { reason })
    return response.data
  },

  confirm: async (id: string): Promise<Appointment> => {
    const response = await api.post(`/operations/appointments/${id}/confirm/`)
    return response.data
  },

  checkIn: async (id: string): Promise<{ appointment: Appointment; job: JobCard }> => {
    const response = await api.post(`/operations/appointments/${id}/check_in/`)
    return response.data
  },
}

// ============================================================
// DASHBOARD
// ============================================================

export const dashboardService = {
  getGanttData: async (date: string): Promise<GanttDashboardData> => {
    const response = await api.get('/operations/dashboard/gantt/', { params: { date } })
    return response.data
  },

  getKPIs: async (): Promise<DashboardKPIs> => {
    const response = await api.get('/operations/dashboard/kpi/')
    return response.data
  },

  // Drag-drop assignment from Gantt
  assignJobToTechnician: async (jobId: string, technicianId: string, startTime: string, estimatedHours: number): Promise<JobAssignment> => {
    const response = await api.post('/operations/dashboard/assign/', {
      job_id: jobId,
      technician_id: technicianId,
      start_time: startTime,
      estimated_hours: estimatedHours,
    })
    return response.data
  },

  assignJobToBay: async (jobId: string, bayId: string, startTime: string): Promise<BayAssignment> => {
    const response = await api.post('/operations/dashboard/assign_bay/', {
      job_id: jobId,
      bay_id: bayId,
      start_time: startTime,
    })
    return response.data
  },
}
