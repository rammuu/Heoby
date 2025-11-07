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

  // 유저
  USER: {
    ME: "/users/me",
  },

  // 허수아비
  HEOBY: {
    LIST: "/dashboard/scarecrows",
  },

  // 날씨
  WEATHER: {
    FORECAST: (crowId: string) => `/dashboard/weather/${crowId}`,
  },

  // 알림
  NOTIFICATION: {
    BASE: "/dashboard/alarms",
    MARK_AS_READ: (alertId: string) => `/dashboard/alarms/${alertId}/read`,
    DELETE: (alertId: string) => `/dashboard/alarms/${alertId}`,
  },

  CCTV: {
    WORKERS: "/dashboard/workers",
  },
} as const;
