import apiClient from "../../../api/rest/client";
import type { UserType } from "../type/user";

// 로그인 요청 타입
export interface LoginRequest {
  email: string;
  password: string;
}

// 로그인 응답 타입
export interface LoginResponse {
  accessToken: string;
  user: UserType;
}

// 토큰 갱신 응답 타입
export interface RefreshResponse {
  accessToken: string;
}

/**
 * 로그인 API
 * @param credentials - 이메일, 비밀번호
 * @returns 액세스 토큰 + 사용자 정보
 *
 * 백엔드는 리프레시 토큰을 HttpOnly Cookie로 Set-Cookie 헤더에 담아 응답
 * Set-Cookie: refreshToken=xxx; HttpOnly; Secure; SameSite=Strict; Max-Age=604800
 */
export const login = async (
  credentials: LoginRequest
): Promise<LoginResponse> => {
  const response = await apiClient.post<LoginResponse>(
    "/auth/login",
    credentials,
    {
      withCredentials: true, // 쿠키 전송/수신 활성화
    }
  );
  return response.data;
};

/**
 * 로그아웃 API
 * 백엔드에서 refreshToken 쿠키를 삭제
 */
export const logout = async (): Promise<void> => {
  await apiClient.post(
    "/auth/logout",
    {},
    {
      withCredentials: true, // 쿠키 전송
    }
  );
};

/**
 * 토큰 갱신 API
 * HttpOnly Cookie의 리프레시 토큰을 사용하여 새 액세스 토큰 발급
 * @returns 새로운 액세스 토큰
 */
export const refreshToken = async (): Promise<RefreshResponse> => {
  const response = await apiClient.post<RefreshResponse>(
    "/auth/refresh",
    {},
    {
      withCredentials: true, // 쿠키 전송
    }
  );
  return response.data;
};

/**
 * 현재 사용자 정보 조회 API
 * 액세스 토큰으로 사용자 정보 조회
 */
export const getCurrentUser = async (): Promise<UserType> => {
  const response = await apiClient.get<UserType>("/auth/me");
  return response.data;
};
