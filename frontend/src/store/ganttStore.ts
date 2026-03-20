import { create } from 'zustand';
import {
  BayTimeline,
  TechnicianTimeline,
  GanttView,
  WorkshopCapacity,
  PromiseTimeRequest,
  PromiseTimeResponse,
  ConflictCheckRequest,
  ConflictCheckResponse,
} from '../types/gantt';
import { ganttService } from '../services/ganttService';

interface GanttState {
  view: GanttView;
  bayTimeline: BayTimeline[];
  technicianTimeline: TechnicianTimeline[];
  capacity: WorkshopCapacity | null;
  isLoading: boolean;
  error: string | null;

  setView: (view: GanttView) => void;
  refreshBayTimeline: (startDate?: string, endDate?: string) => Promise<void>;
  refreshTechnicianTimeline: (startDate?: string, endDate?: string) => Promise<void>;
  refreshCapacity: () => Promise<void>;
  calculatePromiseTime: (req: PromiseTimeRequest) => Promise<PromiseTimeResponse | null>;
  checkConflicts: (req: ConflictCheckRequest) => Promise<ConflictCheckResponse | null>;
}

export const useGanttStore = create<GanttState>((set) => ({
  view: 'bay',
  bayTimeline: [],
  technicianTimeline: [],
  capacity: null,
  isLoading: false,
  error: null,

  setView: (view) => set({ view }),

  refreshBayTimeline: async (startDate?: string, endDate?: string) => {
    set({ isLoading: true, error: null });
    try {
      const res = await ganttService.fetchBayTimeline(startDate, endDate);
      set({ bayTimeline: res.timeline as BayTimeline[], isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to load bay timeline', isLoading: false });
    }
  },

  refreshTechnicianTimeline: async (startDate?: string, endDate?: string) => {
    set({ isLoading: true, error: null });
    try {
      const res = await ganttService.fetchTechnicianTimeline(startDate, endDate);
      set({ technicianTimeline: res.timeline as TechnicianTimeline[], isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to load technician timeline', isLoading: false });
    }
  },

  refreshCapacity: async () => {
    set({ isLoading: true, error: null });
    try {
      const capacity = await ganttService.fetchCapacity();
      set({ capacity, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to load capacity', isLoading: false });
    }
  },

  calculatePromiseTime: async (req: PromiseTimeRequest) => {
    try {
      return await ganttService.calculatePromiseTime(req);
    } catch {
      return null;
    }
  },

  checkConflicts: async (req: ConflictCheckRequest) => {
    try {
      return await ganttService.checkConflicts(req);
    } catch {
      return null;
    }
  },
}));
