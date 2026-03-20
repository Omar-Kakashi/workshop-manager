/**
 * Gantt Dashboard TypeScript Types
 */

export type JobStatus =
  | 'pending'
  | 'in_progress'
  | 'paused'
  | 'awaiting_parts'
  | 'awaiting_approval'
  | 'quality_check'
  | 'completed'
  | 'invoiced';

export type AssignmentStatus = 'pending' | 'in_progress' | 'paused' | 'completed' | 'blocked';

export type BayType = 'general' | 'diagnostic' | 'alignment' | 'bodywork' | 'paint';

export type Priority = 'urgent' | 'high' | 'normal' | 'low';

/**
 * Job Assignment represents a job on the Gantt timeline
 */
export interface JobAssignment {
  id: string | number;
  job_card_number: string;
  service_type: string;
  start_time: string;
  end_time: string;
  status: AssignmentStatus;
}

export interface GanttJob {
  job_id: number;
  job_number: string;
  customer_name: string;
  vehicle: string;
  status: JobStatus;
  started_at: string | null;
  promised_at: string | null;
  estimated_hours: number;
  priority: Priority;
}

export interface BayTimeline {
  bay_id: number;
  bay_name: string;
  bay_type: BayType;
  assignments: JobAssignment[];
  conflicts?: number;
}

export type BayTimelineItem = BayTimeline;

export interface TechnicianAssignment {
  assignment_id: number;
  job_id: number;
  job_number: string;
  customer_name: string;
  vehicle: string;
  status: AssignmentStatus;
  estimated_hours: number;
  actual_hours: number;
  started_at: string | null;
}

export interface TechnicianTimeline {
  technician_id: number;
  technician_name: string;
  specialty: string;
  daily_objective: number;
  completed_hours: number;
  progress_percentage: number;
  utilization_percentage: number;
  assignments: TechnicianAssignment[];
  conflicts?: number;
}

export type TechnicianTimelineItem = TechnicianTimeline;

export interface WorkshopCapacity {
  bays: {
    total: number;
    occupied: number;
    free: number;
    utilization_percentage: number;
  };
  technicians: {
    total: number;
    busy: number;
    available: number;
    utilization_percentage: number;
  };
  time: {
    current_time: string;
    end_of_day: string;
    hours_remaining: number;
  };
  capacity: {
    estimated_hours: number;
    estimated_revenue_potential: number;
  };
  active_jobs?: number;
  overdue_jobs?: number;
}

export interface PromiseTimeRequest {
  estimated_hours: number;
  priority: Priority;
}

export interface PromiseTimeResponse {
  estimated_hours: number;
  priority: Priority;
  recommended_promise_time: string;
  calculation_time: string;
}

export interface ConflictCheckRequest {
  bay_id: number;
  start_time: string;
  end_time: string;
}

export interface SchedulingConflict {
  job_id: number;
  job_number: string;
  customer: string;
  vehicle: string;
  start_time: string | null;
  end_time: string | null;
}

export interface ConflictCheckResponse {
  has_conflicts: boolean;
  conflict_count: number;
  conflicts: SchedulingConflict[];
}

export interface GanttTimelineResponse {
  start_date: string;
  end_date: string;
  timeline: BayTimeline[] | TechnicianTimeline[];
}

export type GanttView = 'bay' | 'technician' | 'group';

export interface GanttFilters {
  view: GanttView;
  date: Date;
  status?: JobStatus[];
  priority?: Priority[];
  bay_type?: BayType[];
  technician_id?: number;
  show_completed?: boolean;
}
