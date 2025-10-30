import type { AxiosResponse, InternalAxiosRequestConfig } from "axios";
import { AxiosError } from "axios";
import toast from "react-hot-toast";
import { refreshToken } from "../../features/auth/api/authApi";
import { useAuthStore } from "../../store/authStore";
import apiClient from "./client";
import {
  convertAxiosError,
  isNetworkError,
  isTimeoutError,
  isUnauthorizedError,
} from "./errors";

// 토큰 갱신 중복 방지를 위한 변수
let isRefreshing = false;
let refreshSubscribers: ((token: string) => void)[] = [];

// 토큰 갱신 완료 시 대기 중인 요청들에 새 토큰 전달
const onRefreshed = (token: string) => {
  refreshSubscribers.forEach((callback) => callback(token));
  refreshSubscribers = [];
};

// 토큰 갱신 대기 큐에 추가
const addRefreshSubscriber = (callback: (token: string) => void) => {
  refreshSubscribers.push(callback);
};

// Request Interceptor
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // Zustand store에서 토큰 가져오기
    const token = useAuthStore.getState().accessToken;

    // 토큰이 있으면 Authorization 헤더에 추가
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    // 요청 로깅 (개발 환경에서만)
    if (import.meta.env.DEV) {
      console.log("🚀 Request:", {
        method: config.method?.toUpperCase(),
        url: config.url,
        data: config.data,
      });
    }

    return config;
  },
  (error: AxiosError) => {
    console.error("❌ Request Error:", error);
    return Promise.reject(error);
  }
);

// Response Interceptor
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // 응답 로깅 (개발 환경에서만)
    if (import.meta.env.DEV) {
      console.log("✅ Response:", {
        status: response.status,
        url: response.config.url,
        data: response.data,
      });
    }

    return response;
  },
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & {
      _retry?: boolean;
    };

    // AxiosError를 커스텀 에러로 변환
    const customError: Error = convertAxiosError(error);

    // 에러 로깅 (개발 환경에서만)
    if (import.meta.env.DEV) {
      console.error("❌ Error:", {
        name: customError.name,
        message: customError.message,
        originalError: error,
      });
    }

    // 401 에러이고, 재시도하지 않은 경우, refresh 엔드포인트가 아닌 경우
    if (
      isUnauthorizedError(customError) &&
      !originalRequest._retry &&
      originalRequest.url !== "/auth/refresh" &&
      originalRequest.url !== "/auth/login"
    ) {
      if (isRefreshing) {
        // 이미 토큰 갱신 중이면 대기
        return new Promise((resolve) => {
          addRefreshSubscriber((token: string) => {
            if (originalRequest.headers) {
              originalRequest.headers.Authorization = `Bearer ${token}`;
            }
            resolve(apiClient(originalRequest));
          });
        });
      }

      originalRequest._retry = true;
      isRefreshing = true;

      try {
        // 토큰 갱신 시도
        const { accessToken: newAccessToken } = await refreshToken();

        // Zustand store에 새 토큰 저장
        useAuthStore.getState().setAccessToken(newAccessToken);

        // 대기 중인 요청들에 새 토큰 전달
        onRefreshed(newAccessToken);

        // 원래 요청에 새 토큰 적용
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
        }

        // 원래 요청 재시도
        return apiClient(originalRequest);
      } catch (refreshError) {
        // 토큰 갱신 실패 - 로그아웃 처리
        useAuthStore.getState().clearAuth();
        toast.error("인증이 만료되었습니다. 다시 로그인해주세요.");

        // 로그인 페이지로 리다이렉트
        if (typeof window !== "undefined") {
          const basePath = import.meta.env.VITE_BASE_PATH ?? "/";
          const normalizedBasePath = basePath.endsWith("/")
            ? basePath.slice(0, -1)
            : basePath;
          window.location.href = `${normalizedBasePath}/login`;
        }

        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    // 에러 타입별 처리 및 토스트 표시
    if (isUnauthorizedError(customError)) {
      // 인증 실패 (토큰 갱신도 실패한 경우)
      toast.error("인증이 만료되었습니다. 다시 로그인해주세요.");
    } else if (isNetworkError(customError)) {
      // 네트워크 에러
      toast.error("서버와 연결할 수 없습니다. 네트워크를 확인해주세요.");
    } else if (isTimeoutError(customError)) {
      // 타임아웃 에러
      toast.error("요청 시간이 초과되었습니다. 다시 시도해주세요.");
    } else {
      // 기타 API 에러
      const errorMessage =
        (customError as Error).message || "알 수 없는 오류가 발생했습니다.";
      toast.error(errorMessage);
    }

    // 커스텀 에러를 반환
    return Promise.reject(customError);
  }
);

export default apiClient;
