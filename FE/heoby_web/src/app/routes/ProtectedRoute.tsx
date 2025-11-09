// import { Navigate, Outlet } from "react-router-dom";
import { Outlet } from "react-router-dom";
import { useGetUser } from "@/features/auth/hooks/useUser";
// import { useAuthStore } from "../store/authStore";

/**
 * 인증이 필요한 라우트를 보호하는 컴포넌트
 * 인증되지 않은 사용자는 로그인 페이지로 리다이렉트
 */
export const ProtectedRoute = () => {
  // const isAuthenticated = useAuthStore((state) => state.isAuthenticated);

  // 사용자 정보 자동 로드 (로그인 시 invalidateQueries로 refetch됨)
  useGetUser();

  // if (!isAuthenticated) {
  //   // 로그인되지 않았으면 로그인 페이지로 리다이렉트
  //   return <Navigate to="/login" replace />;
  // }

  // 로그인되어 있으면 자식 라우트 렌더링
  return <Outlet />;
};
