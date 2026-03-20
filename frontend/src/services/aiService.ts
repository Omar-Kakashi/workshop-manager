/**
 * AI Assistant API Service
 */
import apiClient from './apiClient';
import {
  AIInsight,
  AIQuery,
  AIQueryRequest,
  AIQueryResponse,
  AIInsightSummary,
  AIRecommendationAction,
  InsightSeverity,
  InsightType,
} from '../types/ai';

export const aiService = {
  async fetchInsights(params?: {
    type?: InsightType;
    severity?: InsightSeverity;
    is_read?: boolean;
    is_dismissed?: boolean;
    exclude_expired?: boolean;
  }): Promise<AIInsight[]> {
    const response = await apiClient.get('/ai/insights/', { params });
    return response.data as AIInsight[];
  },

  async fetchInsightSummary(): Promise<AIInsightSummary> {
    const response = await apiClient.get('/ai/insights/summary/');
    return response.data as AIInsightSummary;
  },

  async generateInsights(): Promise<{ count: number; insights: AIInsight[] }> {
    const response = await apiClient.post('/ai/insights/generate_all/');
    return response.data as { count: number; insights: AIInsight[] };
  },

  async getInsight(id: number): Promise<AIInsight> {
    const response = await apiClient.get(`/ai/insights/${id}/`);
    return response.data as AIInsight;
  },

  async markInsightRead(id: number): Promise<AIInsight> {
    const response = await apiClient.post(`/ai/insights/${id}/mark_read/`);
    return response.data as AIInsight;
  },

  async dismissInsight(id: number): Promise<AIInsight> {
    const response = await apiClient.post(`/ai/insights/${id}/dismiss/`);
    return response.data as AIInsight;
  },

  async askAI(request: AIQueryRequest): Promise<AIQueryResponse> {
    const response = await apiClient.post('/ai/queries/ask/', request);
    return response.data as AIQueryResponse;
  },

  async fetchQueryHistory(limit: number = 20): Promise<AIQuery[]> {
    const response = await apiClient.get('/ai/queries/history/', { params: { limit } });
    return response.data as AIQuery[];
  },

  async completeAction(actionId: number): Promise<AIRecommendationAction> {
    const response = await apiClient.post(`/ai/actions/${actionId}/complete/`);
    return response.data as AIRecommendationAction;
  },

  async dismissAction(actionId: number): Promise<AIRecommendationAction> {
    const response = await apiClient.post(`/ai/actions/${actionId}/dismiss/`);
    return response.data as AIRecommendationAction;
  },
};
