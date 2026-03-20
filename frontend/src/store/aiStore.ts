import { create } from 'zustand';
import { AIInsight, AIInsightSummary, AIQuery, AIQueryRequest, AIQueryResponse } from '../types/ai';
import { aiService } from '../services/aiService';

interface AIState {
  insights: AIInsight[];
  summary: AIInsightSummary | null;
  queries: AIQuery[];
  lastResponse: AIQueryResponse | null;
  isLoading: boolean;
  error: string | null;

  refreshSummary: () => Promise<void>;
  refreshInsights: () => Promise<void>;
  generateInsights: () => Promise<void>;
  loadHistory: (limit?: number) => Promise<void>;
  ask: (req: AIQueryRequest) => Promise<void>;
  markRead: (id: number) => Promise<void>;
  dismiss: (id: number) => Promise<void>;
}

export const useAIStore = create<AIState>((set, get) => ({
  insights: [],
  summary: null,
  queries: [],
  lastResponse: null,
  isLoading: false,
  error: null,

  refreshSummary: async () => {
    set({ isLoading: true, error: null });
    try {
      const summary = await aiService.fetchInsightSummary();
      set({ summary, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to load AI summary', isLoading: false });
    }
  },

  refreshInsights: async () => {
    set({ isLoading: true, error: null });
    try {
      const insights = await aiService.fetchInsights({ exclude_expired: true, is_dismissed: false });
      set({ insights, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to load AI insights', isLoading: false });
    }
  },

  generateInsights: async () => {
    set({ isLoading: true, error: null });
    try {
      await aiService.generateInsights();
      await get().refreshInsights();
      await get().refreshSummary();
      set({ isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to generate insights', isLoading: false });
    }
  },

  loadHistory: async (limit: number = 20) => {
    set({ isLoading: true, error: null });
    try {
      const queries = await aiService.fetchQueryHistory(limit);
      set({ queries, isLoading: false });
    } catch (e: any) {
      set({ error: e?.message || 'Failed to load query history', isLoading: false });
    }
  },

  ask: async (req: AIQueryRequest) => {
    set({ isLoading: true, error: null });
    try {
      const lastResponse = await aiService.askAI(req);
      set({ lastResponse, isLoading: false });
      await get().loadHistory();
    } catch (e: any) {
      set({ error: e?.message || 'Failed to query AI assistant', isLoading: false });
    }
  },

  markRead: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      const updated = await aiService.markInsightRead(id);
      set({
        insights: get().insights.map((i) => (i.id === id ? updated : i)),
        isLoading: false,
      });
      await get().refreshSummary();
    } catch (e: any) {
      set({ error: e?.message || 'Failed to mark insight read', isLoading: false });
    }
  },

  dismiss: async (id: number) => {
    set({ isLoading: true, error: null });
    try {
      const updated = await aiService.dismissInsight(id);
      set({
        insights: get().insights.map((i) => (i.id === id ? updated : i)),
        isLoading: false,
      });
      await get().refreshSummary();
    } catch (e: any) {
      set({ error: e?.message || 'Failed to dismiss insight', isLoading: false });
    }
  },
}));
