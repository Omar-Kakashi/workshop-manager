/**
 * WebSocket Service for Django Channels (native WebSocket, not Socket.IO)
 */

export type GanttWsEvent =
  | { type: 'pong' }
  | { type: 'job_update'; job: any }
  | { type: 'bay_update'; bay: any }
  | { type: 'assignment_update'; assignment: any }
  | { type: string; [key: string]: any };

export type AIWsEvent =
  | { type: 'new_insight'; insight: any }
  | { type: string; [key: string]: any };

type OnMessage<T> = (event: T) => void;

interface ConnectOptions<T> {
  onOpen?: () => void;
  onClose?: (ev: CloseEvent) => void;
  onError?: (ev: Event) => void;
  onMessage?: OnMessage<T>;
}

function buildWsUrl(path: string): string {
  const base = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000';
  const normalizedBase = base.endsWith('/') ? base.slice(0, -1) : base;
  return `${normalizedBase}${path}`;
}

function safeJsonParse<T>(value: string): T | null {
  try {
    return JSON.parse(value) as T;
  } catch {
    return null;
  }
}

class WebsocketService {
  private ganttSocket: WebSocket | null = null;
  private aiSocket: WebSocket | null = null;
  private ganttPingTimer: number | null = null;

  connectGantt(tenantId: string | number, options: ConnectOptions<GanttWsEvent> = {}): WebSocket {
    this.disconnectGantt();

    const url = buildWsUrl(`/ws/gantt/${tenantId}/`);
    const ws = new WebSocket(url);
    this.ganttSocket = ws;

    ws.onopen = () => {
      options.onOpen?.();
      this.ganttPingTimer = window.setInterval(() => {
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(JSON.stringify({ type: 'ping' }));
        }
      }, 30000);
    };

    ws.onmessage = (messageEvent) => {
      const parsed = safeJsonParse<GanttWsEvent>(messageEvent.data);
      if (parsed) {
        options.onMessage?.(parsed);
      }
    };

    ws.onerror = (ev) => {
      options.onError?.(ev);
    };

    ws.onclose = (ev) => {
      options.onClose?.(ev);
      if (this.ganttPingTimer) {
        window.clearInterval(this.ganttPingTimer);
        this.ganttPingTimer = null;
      }
    };

    return ws;
  }

  connectAIInsights(tenantId: string | number, options: ConnectOptions<AIWsEvent> = {}): WebSocket {
    this.disconnectAI();

    const url = buildWsUrl(`/ws/ai-insights/${tenantId}/`);
    const ws = new WebSocket(url);
    this.aiSocket = ws;

    ws.onopen = () => options.onOpen?.();
    ws.onmessage = (messageEvent) => {
      const parsed = safeJsonParse<AIWsEvent>(messageEvent.data);
      if (parsed) {
        options.onMessage?.(parsed);
      }
    };
    ws.onerror = (ev) => options.onError?.(ev);
    ws.onclose = (ev) => options.onClose?.(ev);

    return ws;
  }

  disconnectGantt(): void {
    if (this.ganttPingTimer) {
      window.clearInterval(this.ganttPingTimer);
      this.ganttPingTimer = null;
    }
    if (this.ganttSocket) {
      this.ganttSocket.close();
      this.ganttSocket = null;
    }
  }

  disconnectAI(): void {
    if (this.aiSocket) {
      this.aiSocket.close();
      this.aiSocket = null;
    }
  }

  disconnectAll(): void {
    this.disconnectGantt();
    this.disconnectAI();
  }
}

const websocketService = new WebsocketService();
export default websocketService;
