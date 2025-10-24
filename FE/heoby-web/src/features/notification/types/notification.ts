// 알림 레벨 (긴급도)
export const NotificationLevel = {
  EMERGENCY: "긴급",
  WARNING: "주의",
  NORMAL: "정상",
} as const;

export type NotificationLevel =
  (typeof NotificationLevel)[keyof typeof NotificationLevel];

// 알림 카테고리 (종류)
export const NotificationCategory = {
  INTRUDER: "침입자",
  WILDLIFE: "야생동물",
  HEATSTROKE: "열사병",
} as const;

export type NotificationCategory =
  (typeof NotificationCategory)[keyof typeof NotificationCategory];

export interface Notification {
  id: number;
  level: NotificationLevel;
  category: NotificationCategory;
  message: string;
  date: Date;
  isRead: boolean;
  imageUrl?: string;
}

export interface NotificationSummary {
  EMERGENCY: number;
  WARNING: number;
  NORMAL: number;
  TOTAL: number;
  UNREAD: number;
}
