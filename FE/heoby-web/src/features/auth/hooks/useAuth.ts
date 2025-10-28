import { useState } from "react";
import { useAuthStore } from "../../../store/authStore";
import * as authApi from "../api/authApi";
import type { LoginRequest } from "../api/authApi";
import toast from "react-hot-toast";

export const useAuth = () => {
  const { user, isAuthenticated, setAuth, clearAuth } = useAuthStore();
  const [isLoading, setIsLoading] = useState(false);

  /**
   * 로그인
   */
  const login = async (credentials: LoginRequest) => {
    setIsLoading(true);
    try {
      const { accessToken, user } = await authApi.login(credentials);

      // Zustand store에 저장 (메모리)
      setAuth(accessToken, user);

      toast.success(`환영합니다, ${user.username}님!`);
      return true;
    } catch (error) {
      console.error("Login failed:", error);
      // 에러는 interceptor에서 이미 토스트 표시됨
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * 로그아웃
   */
  const logout = async () => {
    setIsLoading(true);
    try {
      // 백엔드에 로그아웃 요청 (HttpOnly Cookie 삭제)
      await authApi.logout();

      // Zustand store 초기화
      clearAuth();

      toast.success("로그아웃되었습니다.");
      return true;
    } catch (error) {
      console.error("Logout failed:", error);
      // 에러가 발생해도 클라이언트 상태는 초기화
      clearAuth();
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * 사용자 정보 갱신
   */
  const refreshUser = async () => {
    try {
      const user = await authApi.getCurrentUser();
      const accessToken = useAuthStore.getState().accessToken;

      if (accessToken) {
        setAuth(accessToken, user);
      }

      return user;
    } catch (error) {
      console.error("Failed to refresh user:", error);
      return null;
    }
  };

  return {
    user,
    isAuthenticated,
    isLoading,
    login,
    logout,
    refreshUser,
  };
};
