/**
 * API 엔드포인트 상수
 * 모든 API 엔드포인트를 중앙에서 관리합니다.
 */

export const ENDPOINTS = {
  // 인증
  AUTH: {
    LOGIN: "/auth/login",
    LOGOUT: "/auth/logout",
    REFRESH: "/auth/refresh",
    SIGNUP: "/auth/signup",
  },

  // 허수아비
  HEOBY: {
    LIST: "/heoby",
    DETAIL: (id: number) => `/heoby/${id}`,
    CREATE: "/heoby",
    UPDATE: (id: number) => `/heoby/${id}`,
    DELETE: (id: number) => `/heoby/${id}`,
    STATUS: (id: number) => `/heoby/${id}/status`,
  },

  // 날씨
  WEATHER: {
    CURRENT: (latitude: number, longitude: number) =>
      `/weather/current?lat=${latitude}&lng=${longitude}`,
    FORECAST: (latitude: number, longitude: number) =>
      `/weather/forecast?lat=${latitude}&lng=${longitude}`,
  },

  // 알림
  NOTIFICATION: {
    BASE: "/notifications",
    LIST: "/notifications/list",
    SUMMARY: "/notifications/summary",
    READ: (id: number) => `/notifications/${id}/read`,
    DELETE: (id: number) => `/notifications/${id}`,
  },
} as const;
