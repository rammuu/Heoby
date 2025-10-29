import { ConnectionError, MessageError } from "./errors";
import { HandlerRegistry } from "./handlers";
import type { IncomingMessage, OutgoingMessage, WSStatus } from "./types";

/**
 * 지수 백오프 계산 (최대 30초)
 */
function expoBackoff(attempt: number): number {
  return Math.min(1000 * Math.pow(2, attempt), 30000);
}

type ClientOptions = {
  url: string;
  heartbeatIntervalMs?: number; // ping 주기
  pongTimeoutMs?: number; // pong 대기
  maxReconnectAttempts?: number; // 무제한이면 Infinity
  getToken?: () => string | null; // 인증 토큰 가져오기
};

export class WSClient {
  private ws?: WebSocket;
  private status: WSStatus = "CLOSED";
  private handlers = new HandlerRegistry();
  private hbTimer?: number;
  private pongTimer?: number;
  private reconnectAttempt = 0;
  private closedByUser = false;
  private opts: ClientOptions;

  constructor(opts: ClientOptions) {
    this.opts = opts;
  }

  getStatus(): WSStatus {
    return this.status;
  }

  connect() {
    if (this.ws && (this.status === "OPEN" || this.status === "CONNECTING"))
      return;
    this.closedByUser = false;
    this.setStatus("CONNECTING");

    try {
      this.ws = new WebSocket(this.opts.url);
    } catch (e) {
      this.setStatus("CLOSED");
      throw new ConnectionError(
        `Failed to construct WebSocket: ${(e as Error).message}`
      );
    }

    this.ws.onopen = () => {
      this.setStatus("OPEN");
      this.reconnectAttempt = 0;
      this.startHeartbeat();

      // 연결 성공 시 자동 인증
      if (this.opts.getToken) {
        const token = this.opts.getToken();
        if (token) {
          try {
            this.send({ type: "auth", payload: { token } });
          } catch (e) {
            console.error("Failed to send auth message:", e);
          }
        }
      }
    };

    this.ws.onmessage = (ev) => this.handleMessage(ev.data);
    this.ws.onerror = () => {
      // 브라우저 WS는 구체 info를 잘 안줌. onclose에서 재연결 처리.
    };
    this.ws.onclose = () => {
      this.stopHeartbeat();
      this.setStatus("CLOSED");
      if (!this.closedByUser) this.scheduleReconnect();
    };
  }

  private setStatus(s: WSStatus) {
    this.status = s;
    // 필요하다면 상태 변경 이벤트도 emit할 수 있음
  }

  private scheduleReconnect() {
    const max = this.opts.maxReconnectAttempts ?? Infinity;
    if (this.reconnectAttempt >= max) return;
    const delay = expoBackoff(this.reconnectAttempt++);
    setTimeout(() => this.connect(), delay);
  }

  private startHeartbeat() {
    const interval = this.opts.heartbeatIntervalMs ?? 15000;
    const pongTimeout = this.opts.pongTimeoutMs ?? 5000;

    const sendPing = () => {
      if (!this.ws || this.status !== "OPEN") return;
      try {
        this.ws.send(JSON.stringify({ type: "ping", ts: Date.now() }));
      } catch {
        // send 실패 시 close로 이어질 테니 여기선 무시
      }
      // 일정 시간 내 pong 없으면 연결 끊고 재연결
      if (this.pongTimer) {
        clearTimeout(this.pongTimer);
      }
      this.pongTimer = window.setTimeout(() => {
        this.ws?.close(); // onclose에서 재연결
      }, pongTimeout);
    };

    if (this.hbTimer) {
      clearInterval(this.hbTimer);
    }
    this.hbTimer = window.setInterval(sendPing, interval);
  }

  private stopHeartbeat() {
    if (this.hbTimer) {
      clearInterval(this.hbTimer);
    }
    if (this.pongTimer) {
      clearTimeout(this.pongTimer);
    }
    this.hbTimer = undefined;
    this.pongTimer = undefined;
  }

  private handleMessage(raw: string | ArrayBuffer) {
    let msg: IncomingMessage;
    try {
      const text =
        typeof raw === "string"
          ? raw
          : new TextDecoder().decode(raw as ArrayBuffer);

      msg = JSON.parse(text);
    } catch {
      throw new MessageError("Non-JSON message received");
    }

    // 서버가 pong을 이렇게 내려준다고 가정
    if (msg.type === "pong") {
      if (this.pongTimer) {
        clearTimeout(this.pongTimer);
      }
      return;
    }

    this.handlers.dispatch(msg);
  }

  send<T = unknown>(data: OutgoingMessage<T>) {
    if (this.status !== "OPEN" || !this.ws) {
      throw new ConnectionError("WebSocket not open");
    }
    this.ws.send(JSON.stringify(data));
  }

  on(event: string, cb: (msg: IncomingMessage) => void) {
    return this.handlers.on(event, cb);
  }

  close() {
    this.closedByUser = true;
    this.stopHeartbeat();
    this.handlers.clear();
    this.ws?.close();
    this.setStatus("CLOSED");
  }
}
