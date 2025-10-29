/**
 * WebSocket API 모듈 Export
 */

export { WSClient } from "./client";
export { WS_EVENTS, type WSEvent } from "./events";
export {
  WSBaseError,
  ConnectionError,
  MessageError,
} from "./errors";
export type {
  WSStatus,
  IncomingMessage,
  OutgoingMessage,
  Unsubscribe,
  EventPayloadMap,
} from "./types";
export { HandlerRegistry } from "./handlers";

// 전역 인스턴스와 헬퍼 함수
export { wsClient, initWebSocket, closeWebSocket } from "./instance";
