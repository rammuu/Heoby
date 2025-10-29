import { create } from "zustand";
import type { UserType } from "../features/auth/type/user";

interface AuthStore {
  // 상태
  accessToken: string | null;
  user: UserType | null;
  isAuthenticated: boolean;

  // 액션
  setAuth: (accessToken: string, user: UserType) => void;
  clearAuth: () => void;
  setAccessToken: (token: string) => void;
}

export const useAuthStore = create<AuthStore>((set) => ({
  // 초기 상태
  accessToken: null,
  user: null,
  isAuthenticated: false,

  // 로그인 성공 시 호출
  setAuth: (accessToken, user) =>
    set({
      accessToken,
      user,
      isAuthenticated: true,
    }),

  // 로그아웃 시 호출
  clearAuth: () =>
    set({
      accessToken: null,
      user: null,
      isAuthenticated: false,
    }),

  // 토큰 갱신 시 호출
  setAccessToken: (token) =>
    set({
      accessToken: token,
    }),
}));
