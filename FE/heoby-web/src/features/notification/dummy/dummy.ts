import type { Notification, NotificationSummary } from "../types/notification";
import { NotificationCategory, NotificationLevel } from "../types/notification";

export const dummyNotifications: Notification[] = [
  {
    id: 1,
    level: NotificationLevel.EMERGENCY,
    category: NotificationCategory.INTRUDER,
    message:
      "농장 북쪽 구역에서 침입자가 감지되었습니다. 즉시 확인이 필요합니다.",
    date: new Date("2025-10-24T14:30:00"),
    isRead: false,
    imageUrl: "https://via.placeholder.com/400x300?text=Intruder+Detected",
  },
  {
    id: 2,
    level: NotificationLevel.WARNING,
    category: NotificationCategory.WILDLIFE,
    message: "야생동물이 감지되었습니다. 작물 피해가 예상됩니다.",
    date: new Date("2025-10-24T13:15:00"),
    isRead: false,
    imageUrl: "https://via.placeholder.com/400x300?text=Wildlife+Alert",
  },
  {
    id: 3,
    level: NotificationLevel.WARNING,
    category: NotificationCategory.HEATSTROKE,
    message: "온도가 35도를 초과했습니다. 작업자의 열사병 위험도가 높습니다.",
    date: new Date("2025-10-24T12:45:00"),
    isRead: false,
  },
  {
    id: 4,
    level: NotificationLevel.NORMAL,
    category: NotificationCategory.WILDLIFE,
    message: "야생동물이 농장을 떠났습니다.",
    date: new Date("2025-10-24T11:20:00"),
    isRead: true,
  },
  {
    id: 5,
    level: NotificationLevel.NORMAL,
    category: NotificationCategory.INTRUDER,
    message: "침입자 경보가 해제되었습니다.",
    date: new Date("2025-10-24T10:00:00"),
    isRead: true,
  },
  {
    id: 6,
    level: NotificationLevel.NORMAL,
    category: NotificationCategory.HEATSTROKE,
    message: "온도가 정상 범위로 돌아왔습니다.",
    date: new Date("2025-10-24T09:30:00"),
    isRead: true,
  },
  {
    id: 7,
    level: NotificationLevel.NORMAL,
    category: NotificationCategory.INTRUDER,
    message: "야간 순찰이 완료되었습니다.",
    date: new Date("2025-10-24T08:00:00"),
    isRead: true,
  },
  {
    id: 8,
    level: NotificationLevel.NORMAL,
    category: NotificationCategory.WILDLIFE,
    message: "농장 주변에서 야생동물 활동이 감소했습니다.",
    date: new Date("2025-10-23T18:00:00"),
    isRead: true,
  },
];

export const dummyNotificationSummary: NotificationSummary = {
  EMERGENCY: 1,
  WARNING: 2,
  NORMAL: 5,
  TOTAL: 8,
  UNREAD: 3,
};
