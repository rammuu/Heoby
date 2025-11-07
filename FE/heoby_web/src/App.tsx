import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect } from "react";
import { Toaster } from "react-hot-toast";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { routes } from "./app/routes/routes";
import { useAutoLogin } from "./features/auth/hooks/useAuth";
import { initializeFCM } from "./shared/lib/firebase/fcm";

// React Query 클라이언트 생성
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5분
      retry: 1,
    },
  },
});

// 재귀적으로 라우트 렌더링 (중첩 라우트 지원)
const renderRoutes = (routes: typeof import("./app/routes/routes").routes) => {
  return routes.map((route) => (
    <Route key={route.path} path={route.path} element={route.element}>
      {route.children && renderRoutes(route.children)}
    </Route>
  ));
};

// QueryClientProvider 안에서 실행될 컴포넌트
function AppContent() {
  // 앱 시작 시 자동 로그인 (refreshToken 있으면)
  const { isLoading } = useAutoLogin();

  // FCM 초기화
  useEffect(() => {
    const setupFCM = async () => {
      const result = await initializeFCM((notification) => {
        console.log("알림 수신:", notification);
        // TODO: 알림 처리 로직 추가 (예: 토스트 표시, 알림 목록 업데이트 등)
      });

      if (result) {
        console.log("FCM 초기화 성공, 토큰:", result.token);
        // TODO: 서버에 토큰 전송
      }
    };

    setupFCM();
  }, []);

  // 자동 로그인 진행 중이면 로딩 표시
  if (isLoading) {
    return (
      <div
        style={{
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          height: "100vh",
        }}
      >
        <div>로그인 중...</div>
      </div>
    );
  }

  return (
    <BrowserRouter basename={import.meta.env.VITE_BASE_PATH ?? "/"}>
      <Routes>{renderRoutes(routes)}</Routes>
    </BrowserRouter>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
      <Toaster
        position="top-center"
        toastOptions={{
          duration: 3000,
          style: {
            background: "#363636",
            color: "#fff",
          },
          success: {
            duration: 3000,
            iconTheme: {
              primary: "#4ade80",
              secondary: "#fff",
            },
          },
          error: {
            duration: 4000,
            iconTheme: {
              primary: "#ef4444",
              secondary: "#fff",
            },
          },
        }}
      />
    </QueryClientProvider>
  );
}

export default App;
