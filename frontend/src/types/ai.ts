/**
 * AI Assistant TypeScript Types
 */

export type InsightType =
  | 'capacity'
  | 'production'
  | 'revenue'
  | 'quality'
  | 'retention'
  | 'prediction'
  | 'cost'
  | 'promise_time';

export type InsightSeverity = 'info' | 'warning' | 'critical';

export type ActionType =
  | 'call_customer'
  | 'schedule_meeting'
  | 'send_campaign'
  | 'assign_job'
  | 'adjust_schedule'
  | 'order_parts'
  | 'training';

export type ActionStatus = 'pending' | 'completed' | 'dismissed';

export interface AIRecommendationAction {
  id: number;
  insight: number;
  action_type: ActionType;
  action_type_display: string;
  action_status: ActionStatus;
  action_status_display: string;
  action_data: Record<string, any>;
  executed_by: number | null;
  executed_by_name: string | null;
  executed_at: string | null;
}

export interface AIInsight {
  id: number;
  tenant: number;
  insight_type: InsightType;
  insight_type_display: string;
  severity: InsightSeverity;
  severity_display: string;
  title: string;
  description: string;
  data: Record<string, any>;
  recommendations: string[];
  created_at: string;
  expires_at: string | null;
  is_read: boolean;
  is_dismissed: boolean;
  dismissed_by: number | null;
  dismissed_by_name: string | null;
  dismissed_at: string | null;
  actions: AIRecommendationAction[];
  time_since_created: string;
}

export interface AIQuery {
  id: number;
  tenant: number;
  user: number;
  user_name: string;
  query_text: string;
  response_text: string;
  response_data: Record<string, any>;
  processing_time_ms: number;
  created_at: string;
}

export interface AIQueryRequest {
  query: string;
  context_filters?: Record<string, any>;
}

export interface AIQueryResponse {
  query: string;
  response: string;
  data: Record<string, any>;
  processing_time_ms: number;
  created_at: string;
}

export interface AIInsightSummary {
  total: number;
  unread: number;
  by_severity: {
    critical: number;
    warning: number;
    info: number;
  };
  by_type: Record<InsightType, number>;
}
