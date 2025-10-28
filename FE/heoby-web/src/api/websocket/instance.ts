/**
 * WebSocket 클라이언트 인스턴스
 * 애플리케이션 전역에서 사용하는 단일 WebSocket 연결
 */

import { WSClient } from "./client";

/**
 * 전역 WebSocket 클라이언트 인스턴스
 */
export const wsClient = new WSClient({
  url: import.meta.env.VITE_WS_URL || "ws://localhost:8080/ws",
  heartbeatIntervalMs: 15000, // 15초마다 ping
  pongTimeoutMs: 5000, // pong 대기 5초
  maxReconnectAttempts: 5, // 최대 5번 재연결 시도
  getToken: () => {
    // localStorage에서 토큰 가져오기 (REST API와 동일)
    return localStorage.getItem("accessToken");
  },
});

/**
 * WebSocket 연결 초기화 헬퍼 함수
 * 앱 시작 시 또는 로그인 후 호출
 */
export function initWebSocket() {
  if (wsClient.getStatus() === "CLOSED") {
    wsClient.connect();
  }
}

/**
 * WebSocket 연결 종료 헬퍼 함수
 * 로그아웃 시 호출
 */
export function closeWebSocket() {
  wsClient.close();
}
