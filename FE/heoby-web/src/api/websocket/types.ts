import type { WSEvent } from "./events";

export type WSStatus = "CONNECTING" | "OPEN" | "CLOSED";

export type IncomingMessage<T = unknown> = {
  type: WSEvent | string; // 모르는 타입도 안전히 처리
  payload?: T;
  ts?: number;
};

export type OutgoingMessage<T = unknown> = {
  type: string; // 서버가 요구하는 송신 타입
  payload?: T;
};

export type Unsubscribe = () => void;

// 이벤트별 payload 매핑
export interface EventPayloadMap {
  "notification.new": { id: string; text: string };
  "notification.read": { id: string };
  "heoby.status.update": { status: string };
  "weather.update": { temp: number; sky: string };
}
