import { dummyNotificationSummary } from "../temp/dummy";
import type { Notification, NotificationSummary } from "../types/notification";

const API_BASE_URL = "/api/notifications";

// 새로운 알림 요약 조회
export async function getNotificationSummary(): Promise<NotificationSummary> {
  const response = await fetch(API_BASE_URL);
  if (!response.ok) {
    throw new Error("알림 요약을 불러오는데 실패했습니다.");
  }
  // 임시 더미 데이터 반환
  return dummyNotificationSummary;
  // return response.json();
}

// 모든 알림 조회
export async function getNotifications(): Promise<Notification[]> {
  const response = await fetch(API_BASE_URL);
  if (!response.ok) {
    throw new Error("알림을 불러오는데 실패했습니다.");
  }
  return response.json();
}

// 읽지 않은 알림만 조회
export async function getUnreadNotifications(): Promise<Notification[]> {
  const response = await fetch(`${API_BASE_URL}?unread=true`);
  if (!response.ok) {
    throw new Error("읽지 않은 알림을 불러오는데 실패했습니다.");
  }
  return response.json();
}

// 알림을 읽음 처리
export async function markNotificationAsRead(
  notificationId: number
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/${notificationId}/read`, {
    method: "PATCH",
  });
  if (!response.ok) {
    throw new Error("알림을 읽음 처리하는데 실패했습니다.");
  }
}

// 모든 알림을 읽음 처리
export async function markAllNotificationsAsRead(): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/read-all`, {
    method: "PATCH",
  });
  if (!response.ok) {
    throw new Error("모든 알림을 읽음 처리하는데 실패했습니다.");
  }
}

// 알림 삭제
export async function deleteNotification(
  notificationId: number
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/${notificationId}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error("알림을 삭제하는데 실패했습니다.");
  }
}
