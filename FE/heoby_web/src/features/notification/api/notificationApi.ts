import { apiClient, ENDPOINTS } from "@/api/rest";
import { dummyNotifications, dummyNotificationSummary } from "../dummy/dummy";
import type { Notification, NotificationSummary } from "../types/notification";

/**
 * 새로운 알림 요약 조회
 */
export const getNotificationsSummary =
  async (): Promise<NotificationSummary> => {
    try {
      const response = await apiClient.get<NotificationSummary>(
        ENDPOINTS.NOTIFICATION.SUMMARY
      );
      return response.data;
    } catch (_error) {
      return dummyNotificationSummary;
    }
  };

export const getNotifications = async (): Promise<Notification[]> => {
  try {
    const response = await apiClient.get<Notification[]>(
      ENDPOINTS.NOTIFICATION.LIST
    );
    return response.data;
  } catch (_error) {
    return dummyNotifications;
  }
};

/**
 * 읽지 않은 알림만 조회
 */
export const getUnreadNotifications = async (): Promise<Notification[]> => {
  try {
    const response = await apiClient.get<Notification[]>(
      `${ENDPOINTS.NOTIFICATION.BASE}?unread=true`
    );
    return response.data;
  } catch (error) {
    throw new Error("읽지 않은 알림을 불러오는데 실패했습니다.");
  }
};

/**
 * 알림을 읽음 처리
 */
export const markNotificationAsRead = async (
  notificationId: number
): Promise<void> => {
  try {
    await apiClient.patch(
      `${ENDPOINTS.NOTIFICATION.BASE}/${notificationId}/read`
    );
  } catch (error) {
    throw new Error("알림을 읽음 처리하는데 실패했습니다.");
  }
};

/**
 * 모든 알림을 읽음 처리
 */
export const markAllNotificationsAsRead = async (): Promise<void> => {
  try {
    await apiClient.patch(`${ENDPOINTS.NOTIFICATION.BASE}/read-all`);
  } catch (error) {
    throw new Error("모든 알림을 읽음 처리하는데 실패했습니다.");
  }
};

/**
 * 알림 삭제
 */
export const deleteNotification = async (
  notificationId: number
): Promise<void> => {
  try {
    await apiClient.delete(`${ENDPOINTS.NOTIFICATION.BASE}/${notificationId}`);
  } catch (error) {
    throw new Error("알림을 삭제하는데 실패했습니다.");
  }
};
