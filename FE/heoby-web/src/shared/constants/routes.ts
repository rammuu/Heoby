export const APP_ROUTES = {
  home: "/",
  map: "/map",
  notifications: "/notifications",
  profile: "/profile",
  settings: "/settings",
  login: "/login",
  cctv: "/cctv",
} as const;

export type AppRoute = (typeof APP_ROUTES)[keyof typeof APP_ROUTES];

export const PAGE_TITLES = {
  [APP_ROUTES.map]: "지도",
  [APP_ROUTES.notifications]: "알림",
  [APP_ROUTES.cctv]: "카메라",
} as const;
