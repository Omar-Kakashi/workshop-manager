/**
 * Gantt Dashboard API Service
 */
import apiClient from './apiClient';
import {
  ConflictCheckRequest,
  ConflictCheckResponse,
  GanttTimelineResponse,
  PromiseTimeRequest,
  PromiseTimeResponse,
  WorkshopCapacity,
} from '../types/gantt';

export const ganttService = {
  async fetchBayTimeline(startDate?: string, endDate?: string): Promise<GanttTimelineResponse> {
    const response = await apiClient.get('/operations/gantt/bay_timeline/', {
      params: { start_date: startDate, end_date: endDate },
    });
    return response.data as GanttTimelineResponse;
  },

  async fetchTechnicianTimeline(startDate?: string, endDate?: string): Promise<GanttTimelineResponse> {
    const response = await apiClient.get('/operations/gantt/technician_timeline/', {
      params: { start_date: startDate, end_date: endDate },
    });
    return response.data as GanttTimelineResponse;
  },

  async fetchCapacity(): Promise<WorkshopCapacity> {
    const response = await apiClient.get('/operations/gantt/capacity/');
    return response.data as WorkshopCapacity;
  },

  async calculatePromiseTime(request: PromiseTimeRequest): Promise<PromiseTimeResponse> {
    const response = await apiClient.post('/operations/gantt/calculate_promise_time/', request);
    return response.data as PromiseTimeResponse;
  },

  async checkConflicts(request: ConflictCheckRequest): Promise<ConflictCheckResponse> {
    const response = await apiClient.post('/operations/gantt/check_conflicts/', request);
    return response.data as ConflictCheckResponse;
  },
};
