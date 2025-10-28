export interface UserType {
  uuid: string;
  villageId: string;
  username: string;
  email: string;
  role: UserRoleType;
}

const UserRoleType = {
  USER: "주민",
  LEADER: "이장",
  ADMIN: "관리자",
} as const;

export type UserRoleType = (typeof UserRoleType)[keyof typeof UserRoleType];
