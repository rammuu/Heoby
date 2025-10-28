import type { AxiosResponse, InternalAxiosRequestConfig } from "axios";
import { AxiosError } from "axios";
import toast from "react-hot-toast";
import apiClient from "./client";
import {
  convertAxiosError,
  isNetworkError,
  isTimeoutError,
  isUnauthorizedError,
} from "./errors";

// Request Interceptor
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 로컬 스토리지에서 토큰 가져오기
    const token = localStorage.getItem("accessToken");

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
  (error: AxiosError) => {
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

    // 에러 타입별 처리 및 토스트 표시
    if (isUnauthorizedError(customError)) {
      // 인증 실패 - 토큰 삭제 및 로그인 페이지로 리다이렉트
      toast.error("인증이 만료되었습니다. 다시 로그인해주세요.");
      // TODO: 로그인 페이지로 리다이렉트
      // window.location.href = '/login';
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
