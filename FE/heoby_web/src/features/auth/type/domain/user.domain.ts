export const USER_ROLE = {
  USER: "USER",
  LEADER: "LEADER",
  ADMIN: "ADMIN",
} as const;

export type UserRole = (typeof USER_ROLE)[keyof typeof USER_ROLE];

export interface UserState {
  userUuid: string | null;
  villageId: number | null;
  username: string | null;
  email: string | null;
  role: UserRole | null;
}

interface UserActions {
  setUser: (user: UserState) => void;
  clearUser: () => void;
}

export type UserStore = UserState & UserActions;
