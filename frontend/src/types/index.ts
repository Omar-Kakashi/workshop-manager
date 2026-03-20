// ============================================================
// USER & AUTH TYPES
// ============================================================

export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  role: UserRole
  phone?: string
  avatar?: string
  is_active: boolean
  tenant_id?: string
  skill_level?: 'junior' | 'senior' | 'master'
  created_at: string
  updated_at: string
}

export type UserRole = 
  | 'owner'
  | 'manager'
  | 'advisor'
  | 'engineer'
  | 'technician'
  | 'accountant'
  | 'hr'
  | 'qc'
  | 'customer'

export interface LoginResponse {
  user: User
  access: string
  refresh: string
}

export interface TokenPair {
  access: string
  refresh: string
}

// ============================================================
// TENANT TYPES
// ============================================================

export interface Tenant {
  id: string
  name: string
  slug: string
  subdomain: string
  subscription_plan: SubscriptionPlan
  is_active: boolean
  settings: TenantSettings
  created_at: string
}

export interface SubscriptionPlan {
  id: string
  name: 'basic' | 'premium' | 'ultimate'
  price: number
  currency: string
  features: string[]
}

export interface TenantSettings {
  logo_url?: string
  primary_color?: string
  timezone: string
  currency: string
  language: string
}

// ============================================================
// CUSTOMER TYPES (Phase 2)
// ============================================================

export interface Customer {
  id: string
  customer_number: string
  customer_type: 'individual' | 'company'
  first_name: string
  last_name: string
  display_name: string
  company_name?: string
  tax_id?: string
  contact_person?: string
  email?: string
  phone: string
  phone_secondary?: string
  preferred_contact_method: 'phone' | 'email' | 'whatsapp' | 'sms'
  address_line_1?: string
  address_line_2?: string
  city?: string
  state?: string
  postal_code?: string
  country: string
  preferred_language: 'en' | 'ar'
  accepts_marketing: boolean
  referral_source?: string
  notes?: string
  is_active: boolean
  is_blacklisted: boolean
  blacklist_reason?: string
  has_portal_access: boolean
  is_corporate_account: boolean
  credit_limit?: number
  payment_terms_days?: number
  total_jobs?: number
  total_spent?: number
  created_at: string
  updated_at: string
}

export interface CustomerNote {
  id: string
  customer: string
  note_type: 'general' | 'complaint' | 'follow_up' | 'internal'
  title: string
  content: string
  is_pinned: boolean
  is_follow_up_required: boolean
  follow_up_date?: string
  created_by_name: string
  created_at: string
}

export interface CustomerDocument {
  id: string
  customer: string
  document_type: 'id' | 'trade_license' | 'contract' | 'other'
  name: string
  file: string
  expiry_date?: string
  uploaded_at: string
}

// ============================================================
// VEHICLE TYPES (Phase 2)
// ============================================================

export interface Vehicle {
  id: string
  customer: string
  customer_name?: string
  license_plate: string
  vin?: string
  make: string
  model: string
  year: number
  color?: string
  engine_type?: string
  engine_size?: string
  transmission: 'manual' | 'automatic' | 'cvt' | 'dct' | 'other'
  fuel_type: 'petrol' | 'diesel' | 'electric' | 'hybrid' | 'lpg' | 'cng'
  drive_type?: 'fwd' | 'rwd' | 'awd' | '4wd'
  body_type?: string
  doors?: number
  seats?: number
  current_mileage?: number
  mileage_unit: 'km' | 'miles'
  last_service_date?: string
  last_service_mileage?: number
  insurance_company?: string
  insurance_policy_number?: string
  insurance_expiry?: string
  registration_expiry?: string
  registration_emirate?: string
  vin_decoded_data?: Record<string, unknown>
  notes?: string
  is_active: boolean
  service_count?: number
  photos?: VehiclePhoto[]
  damage_markers?: DamageMarker[]
  created_at: string
  updated_at: string
}

export interface VehiclePhoto {
  id: string
  vehicle: string
  photo_type: 'general' | 'damage' | 'before' | 'after'
  image: string
  description?: string
  uploaded_at: string
}

export type DamageView = 'front' | 'back' | 'left' | 'right' | 'top'

export interface DamageMarker {
  id: string
  vehicle: string
  view: DamageView
  x_position: number
  y_position: number
  damage_type: 'scratch' | 'dent' | 'crack' | 'rust' | 'paint' | 'broken' | 'missing' | 'other'
  severity: 'minor' | 'moderate' | 'major'
  description?: string
  photo?: string
  is_repaired: boolean
  is_pre_existing: boolean
  repaired_job?: string
  marked_at: string
}

export interface VehicleDocument {
  id: string
  vehicle: string
  document_type: 'registration' | 'insurance' | 'service_history' | 'other'
  name: string
  file: string
  expiry_date?: string
  uploaded_at: string
}

export interface VinDecodeResult {
  make: string
  model: string
  year: number
  engine_type?: string
  transmission?: string
  drive_type?: string
  body_type?: string
  fuel_type?: string
  raw_data: Record<string, unknown>
}

// ============================================================
// BAY & SERVICE TYPES (Phase 2)
// ============================================================

export interface ServiceCategory {
  id: string
  name: string
  name_ar?: string
  code: string
  description?: string
  color: string
  icon?: string
  is_active: boolean
  sort_order: number
}

export interface ServiceType {
  id: string
  category: string
  category_name?: string
  name: string
  name_ar?: string
  code: string
  description?: string
  default_duration_hours: number
  flat_rate_price?: number
  hourly_rate?: number
  skill_required: 'junior' | 'senior' | 'master'
  is_active: boolean
  sort_order: number
}

export interface BayType {
  id: string
  name: string
  name_ar?: string
  code: string
  color: string
  capabilities?: string[]
  is_active: boolean
}

export type BayStatus = 'available' | 'occupied' | 'maintenance' | 'reserved'

export interface Bay {
  id: string
  bay_type: string
  bay_type_name?: string
  name: string
  code: string
  description?: string
  current_status: BayStatus
  is_operational: boolean
  out_of_service_reason?: string
  current_job?: string
  current_job_number?: string
  sort_order: number
}

// ============================================================
// JOB CARD TYPES (Phase 2)
// ============================================================

export type JobStatus = 
  | 'pending'
  | 'checked_in'
  | 'pre_inspection'
  | 'quote_sent'
  | 'waiting_approval'
  | 'approved'
  | 'parts_ordering'
  | 'waiting_parts'
  | 'in_progress'
  | 'work_completed'
  | 'quality_check'
  | 'ready'
  | 'delivered'
  | 'on_hold'
  | 'cancelled'

export type JobDepartment = 'receipt' | 'workshop' | 'qc'
export type JobPriority = 'low' | 'medium' | 'high' | 'urgent'

export interface JobCard {
  id: string
  job_number: string
  status: JobStatus
  priority: JobPriority
  department: JobDepartment
  customer: string
  customer_name?: string
  vehicle: string
  vehicle_display?: string
  service_type: string
  service_type_name?: string
  customer_request: string
  diagnosis?: string
  internal_notes?: string
  current_mileage_in?: number
  current_mileage_out?: number
  fuel_level_in?: number
  fuel_level_out?: number
  estimated_hours?: number
  actual_hours?: number
  estimated_completion?: string
  promised_date?: string
  actual_completion?: string
  requires_inspection: boolean
  inspection_type?: 'quick_36' | 'comprehensive_360' | 'custom'
  inspection_completed: boolean
  requires_road_test: boolean
  road_test_completed: boolean
  road_test_notes?: string
  is_warranty_work: boolean
  warranty_reference?: string
  is_insurance_claim: boolean
  insurance_company?: string
  insurance_claim_number?: string
  insurance_approved_amount?: number
  valuables_declaration?: string
  customer_signed_at?: string
  reception_by?: string
  reception_by_name?: string
  advisor_by?: string
  advisor_by_name?: string
  assigned_technicians: string[]
  assigned_technicians_names?: string[]
  checked_in_at?: string
  work_started_at?: string
  work_completed_at?: string
  delivered_at?: string
  service_lines?: JobServiceLine[]
  assignments?: JobAssignment[]
  bay_assignments?: BayAssignment[]
  quotes?: Quote[]
  notes?: string
  assigned_bay_name?: string
  total_amount?: number
  created_by: string
  created_at: string
  updated_at: string
}

export interface JobServiceLine {
  id: string
  job: string
  service_type: string
  service_type_name?: string
  description: string
  status: 'pending' | 'in_progress' | 'completed' | 'cancelled'
  assigned_technician?: string
  assigned_technician_name?: string
  estimated_hours?: number
  actual_hours?: number
  labor_rate?: number
  labor_total?: number
  sequence_order: number
  notes?: string
}

export interface JobStatusHistory {
  id: string
  job: string
  from_status?: JobStatus
  to_status: JobStatus
  changed_by_name: string
  notes?: string
  changed_at: string
}

export interface JobAssignment {
  id: string
  job: string
  technician: string
  technician_name?: string
  service_line?: string
  status: 'assigned' | 'accepted' | 'started' | 'completed' | 'cancelled'
  estimated_hours?: number
  actual_hours?: number
  assigned_at: string
  started_at?: string
  completed_at?: string
  notes?: string
}

export interface BayAssignment {
  id: string
  job: string
  bay: string
  bay_name?: string
  started_at: string
  ended_at?: string
  duration_minutes?: number
  notes?: string
}

export interface TimeEntry {
  id: string
  job: string
  technician: string
  technician_name?: string
  service_line?: string
  clock_in: string
  clock_out?: string
  duration_minutes?: number
  entry_type: 'work' | 'wait' | 'break' | 'road_test'
  wait_reason?: string
  is_billable: boolean
  notes?: string
}

// ============================================================
// INSPECTION TYPES (Phase 2)
// ============================================================

export interface InspectionTemplate {
  id: string
  name: string
  name_ar?: string
  template_type: 'quick_36' | 'comprehensive_360' | 'custom'
  description?: string
  is_default: boolean
  is_active: boolean
  categories?: InspectionCategory[]
}

export interface InspectionCategory {
  id: string
  template: string
  name: string
  name_ar?: string
  description?: string
  sort_order: number
  is_active: boolean
  items?: InspectionItem[]
}

export interface InspectionItem {
  id: string
  category: string
  name: string
  name_ar?: string
  code: string
  description?: string
  sort_order: number
  is_active: boolean
}

export type InspectionResultStatus = 'good' | 'fair' | 'poor' | 'critical' | 'not_applicable'

export interface Inspection {
  id: string
  job: string
  inspection_type: 'pre' | 'post' | 'qc'
  template: string
  template_name?: string
  status: 'pending' | 'in_progress' | 'completed'
  inspector?: string
  inspector_name?: string
  findings?: string
  notes?: string
  overall_condition?: string
  recommendations?: string
  started_at?: string
  completed_at?: string
  results?: InspectionResult[]
  photos?: InspectionPhoto[]
}

export interface InspectionResult {
  id: string
  inspection: string
  item: string
  item_name?: string
  status: InspectionResultStatus
  notes?: string
  recommend_action?: string
  estimated_cost?: number
  add_to_quote: boolean
}

export interface InspectionPhoto {
  id: string
  inspection: string
  item?: string
  photo_type: 'finding' | 'general' | 'damage'
  image: string
  description?: string
  uploaded_at: string
}

// ============================================================
// QUOTE TYPES (Phase 2)
// ============================================================

export type QuoteStatus = 'draft' | 'sent' | 'viewed' | 'approved' | 'partially_approved' | 'rejected' | 'expired' | 'revised'

export interface Quote {
  id: string
  quote_number: string
  job: string
  job_number?: string
  customer?: string
  vehicle?: string
  job_card?: string
  status: QuoteStatus
  revision_number: number
  parent_quote?: string
  is_supplementary: boolean
  supplementary_reason?: string
  subtotal: number
  tax_rate: number
  tax_amount: number
  discount_type: 'percentage' | 'fixed'
  discount_value: number
  discount_amount: number
  discount?: number
  discount_reason?: string
  total: number
  valid_until?: string
  approval_token?: string
  approved_at?: string
  approved_by_customer?: string
  rejection_reason?: string
  customer_notes?: string
  internal_notes?: string
  notes?: string
  items?: QuoteItem[]
  created_by: string
  created_by_name?: string
  created_at: string
  updated_at: string
}

export interface QuoteItem {
  id: string
  quote: string
  item_type: 'labor' | 'part' | 'sublet'
  service_type?: string
  service_type_name?: string
  part?: string
  part_name?: string
  description: string
  quantity: number
  unit: string
  unit_price: number
  discount_percentage: number
  total: number
  is_approved: boolean
  customer_declined: boolean
  technician_notes?: string
  from_inspection?: boolean
  sort_order: number
}

export interface QuoteApprovalLog {
  id: string
  quote: string
  action: 'sent' | 'viewed' | 'approved' | 'partially_approved' | 'rejected'
  action_by_type: 'customer' | 'staff'
  items_approved?: string[]
  items_rejected?: string[]
  notes?: string
  ip_address?: string
  action_at: string
}

// ============================================================
// QC TYPES (Phase 2)
// ============================================================

export interface QCTemplate {
  id: string
  name: string
  name_ar?: string
  description?: string
  is_default: boolean
  is_active: boolean
  items?: QCItem[]
}

export interface QCItem {
  id: string
  template: string
  name: string
  name_ar?: string
  description?: string
  is_critical: boolean
  sort_order: number
  is_active: boolean
}

export interface QCCheck {
  id: string
  job: string
  job_number?: string
  template: string
  template_name?: string
  status: 'pending' | 'in_progress' | 'passed' | 'failed'
  round_number: number
  inspector?: string
  inspector_name?: string
  road_test_required: boolean
  road_test_completed: boolean
  road_test_notes?: string
  road_test_mileage_start?: number
  road_test_mileage_end?: number
  overall_notes?: string
  failure_reason?: string
  started_at?: string
  completed_at?: string
  item_results?: QCItemResult[]
}

export interface QCItemResult {
  id: string
  qc_check: string
  item: string
  item_name?: string
  status: 'pass' | 'fail' | 'not_applicable'
  notes?: string
  photo?: string
}

export interface DeliveryChecklist {
  id: string
  job: string
  vehicle_washed: boolean
  vehicle_vacuumed: boolean
  personal_items_returned: boolean
  tools_removed: boolean
  protective_covers_removed: boolean
  keys_returned: boolean
  documents_returned: boolean
  walk_around_completed: boolean
  customer_briefed: boolean
  customer_satisfied: boolean
  customer_feedback?: string
  photos_taken: boolean
  completed_by?: string
  completed_by_name?: string
  completed_at?: string
}

// ============================================================
// APPOINTMENT TYPES (Phase 2)
// ============================================================

export interface TimeSlot {
  id: string
  day_of_week: number
  start_time: string
  end_time: string
  slot_duration_minutes: number
  max_appointments: number
  is_active: boolean
}

export type AppointmentStatus = 'scheduled' | 'confirmed' | 'checked_in' | 'completed' | 'cancelled' | 'no_show'

export interface Appointment {
  id: string
  customer: string
  customer_name?: string
  vehicle?: string
  vehicle_display?: string
  appointment_date: string
  appointment_time: string
  end_time?: string
  status: AppointmentStatus
  service_type?: string
  service_type_name?: string
  estimated_duration_hours: number
  customer_notes?: string
  internal_notes?: string
  reminder_sent: boolean
  confirmed_at?: string
  job?: string
  job_number?: string
  created_at: string
}

// ============================================================
// GANTT & DASHBOARD TYPES (Phase 2)
// ============================================================

export interface GanttBayData {
  id: string
  name: string
  type: string
  color: string
  timeline: GanttTimelineItem[]
}

export interface GanttTechnicianData {
  id: string
  name: string
  skill_level: string
  avatar?: string
  timeline: GanttTimelineItem[]
}

export interface GanttTimelineItem {
  job_id: string
  job_number: string
  start: string
  end: string
  status: JobStatus
  vehicle?: string
  customer?: string
}

export interface PendingJobForAssignment {
  id: string
  job_number: string
  customer_name: string
  vehicle_display: string
  service_type: string
  priority: JobPriority
  estimated_hours: number
  created_at: string
}

export interface GanttDashboardData {
  date: string
  bays: GanttBayData[]
  technicians: GanttTechnicianData[]
  pending_jobs: PendingJobForAssignment[]
  stats?: {
    active_jobs?: number
    pending_jobs?: number
    completed_today?: number
    average_duration?: number
    total_jobs?: number
    in_progress?: number
    bays_occupied?: number
    techs_active?: number
  }
}

export interface DashboardKPIs {
  jobs: {
    total_today: number
    pending: number
    in_progress: number
    completed_today: number
    waiting_approval: number
    waiting_parts: number
  }
  revenue: {
    today: number
    this_week: number
    this_month: number
  }
  bays: {
    total: number
    available: number
    occupied: number
    maintenance: number
  }
  technicians: {
    total: number
    available: number
    busy: number
  }
  quotes: {
    pending_approval: number
    approved_today: number
    total_value_pending: number
  }
  appointments: {
    today: number
    upcoming_week: number
  }

// ============================================================
// WORKSHOP TIER MANAGEMENT TYPES (Phase 2)
// ============================================================

export type WorkshopTier = 'micro' | 'small' | 'medium' | 'large' | 'enterprise'

export type OrganizationType = 
  | 'simple'
  | 'two_step'
  | 'lateral_group'
  | 'simple_group'
  | 'team'
  | 'super_group'

export type GroupType =
  | 'lateral'
  | 'simple'
  | 'team'
  | 'super_simple'
  | 'super_lateral'
  | 'super_team'

export type GroupRole = 'leader' | 'lead_tech' | 'technician' | 'apprentice'

export type PeriodType = 'daily' | 'weekly' | 'monthly'

export interface WorkshopProfile {
  id: string
  tenant: string
  workshop_tier: WorkshopTier
  organization_type: OrganizationType
  technician_count: number
  bay_count: number
  advisor_count: number
  tier_override: boolean
  enable_qc_workflow: boolean
  enable_inspections: boolean
  enable_appointments: boolean
  enable_gantt: boolean
  tier_display: string
  tier_info?: TierInfo
  created_at: string
  updated_at: string
}

export interface TierInfo {
  tier: WorkshopTier
  description: string
  min_technicians: number
  max_technicians: number
  features: string[]
  enabled_features: Record<string, boolean>
  upgrade_path?: WorkshopTier
  downgrade_path?: WorkshopTier
}

export interface RegionalSettings {
  id: string
  tenant: string
  country_code: string
  city: string
  timezone: string
  currency_code: string
  vat_rate: number
  vat_registration?: string
  work_week_start: number
  work_week_end: number
  weekend_days: string[]
  break_start_time: string
  break_end_time: string
  primary_language: 'en' | 'ar'
  secondary_language?: 'en' | 'ar'
  rtl_enabled: boolean
  date_format: string
  time_format: string
  bilingual_invoices: boolean
  qr_codes_on_invoices: boolean
  amount_in_words_on_invoices: boolean
  ramadan_mode_enabled: boolean
  created_at: string
  updated_at: string
}

export interface ProductionGroup {
  id: string
  tenant: string
  name: string
  group_type: GroupType
  description?: string
  group_leader?: string
  lead_technician?: string
  production_unit_leader?: string
  senior_advisor?: string
  junior_advisor?: string
  assigned_bays: string[]
  max_technicians: number
  is_active: boolean
  member_count?: number
  can_add_member?: boolean
  members?: GroupMembership[]
  created_at: string
  updated_at: string
}

export interface GroupMembership {
  id: string
  group: string
  technician: string
  technician_name?: string
  role: GroupRole
  pay_rate?: number
  override_rate?: number
  joined_at: string
  left_at?: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ProductionObjective {
  id: string
  group: string
  period_type: PeriodType
  period_start: string
  period_end: string
  target_frh: number
  target_units: number
  target_revenue: number
  actual_frh: number
  actual_units: number
  actual_revenue: number
  productivity_percentage: number
  is_met: boolean
  consecutive_misses: number
  call_in_triggered: boolean
  call_in_date?: string
  call_in_notes?: string
  created_at: string
  updated_at: string
}

// ============================================================
// API RESPONSE TYPES
// ============================================================

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ApiError {
  detail: string
  code?: string
  field_errors?: Record<string, string[]>
}
