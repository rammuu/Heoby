import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import {
  NotificationMapper,
  type NotificationDto,
} from "../types/dto/notificationDto";

export const getNotifications = async (): Promise<NotificationDto> => {
  const { data } = await ApiClient.get<NotificationDto>(
    ENDPOINTS.NOTIFICATION.BASE
  );
  return NotificationMapper.assertRes(data);
};

export const markNotificationAsRead = async (
  alertId: string
): Promise<void> => {
  await ApiClient.patch(ENDPOINTS.NOTIFICATION.MARK_AS_READ(alertId));
};

export const deleteNotification = async (alertId: string): Promise<void> => {
  await ApiClient.delete(ENDPOINTS.NOTIFICATION.DELETE(alertId));
};
