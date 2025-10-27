import type { AxiosResponse, InternalAxiosRequestConfig } from "axios";
import { AxiosError } from "axios";
import apiClient from "./client";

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
    // 에러 처리
    if (error.response) {
      const status = error.response.status;

      switch (status) {
        case 401:
          // 인증 실패 - 로그인 페이지로 리다이렉트
          console.error("🔒 Unauthorized: 인증이 필요합니다.");
          localStorage.removeItem("accessToken");
          // TODO: 로그인 페이지로 리다이렉트
          // window.location.href = '/login';
          break;

        case 403:
          // 권한 없음
          console.error("🚫 Forbidden: 접근 권한이 없습니다.");
          break;

        case 404:
          // 리소스를 찾을 수 없음
          console.error("🔍 Not Found: 요청한 리소스를 찾을 수 없습니다.");
          break;

        case 500:
          // 서버 에러
          console.error("💥 Server Error: 서버에서 오류가 발생했습니다.");
          break;

        default:
          console.error(`❌ Error ${status}:`, error.response.data);
      }
    } else if (error.request) {
      // 요청은 보냈지만 응답을 받지 못함
      console.error("📡 Network Error: 서버와 연결할 수 없습니다.");
    } else {
      // 요청 설정 중 에러 발생
      console.error("⚙️ Request Setup Error:", error.message);
    }

    return Promise.reject(error);
  }
);

export default apiClient;
