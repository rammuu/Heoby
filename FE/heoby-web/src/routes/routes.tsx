import { DashboardPage } from "../pages/dashboard/DashboardPage";
import { LandingPage } from "../pages/LandingPage";
import { ProfilePage } from "../pages/ProfilePage";

export interface RouteConfig {
  path: string;
  element: React.ReactNode;
}

export const APP_ROUTES = {
  landing: "/",
  home: "/dashboard",
  map: "/map",
  notifications: "/notifications",
  profile: "/profile",
  settings: "/settings",
} as const;

export const routes: RouteConfig[] = [
  { path: APP_ROUTES.landing, element: <LandingPage /> },
  { path: APP_ROUTES.home, element: <DashboardPage /> },
  { path: APP_ROUTES.map, element: <div>지도 페이지 (준비중)</div> },
  { path: APP_ROUTES.notifications, element: <div>알림 페이지 (준비중)</div> },
  { path: APP_ROUTES.profile, element: <ProfilePage /> },
  { path: APP_ROUTES.settings, element: <div>설정 페이지 (준비중)</div> },
];
