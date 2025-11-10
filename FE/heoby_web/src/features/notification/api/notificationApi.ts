import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { getMockNotification } from "@/shared/mock/data/notification.mock";
import { withMockFallback } from "@/shared/mock/fallback";
import {
  NotificationMapper,
  type NotificationDto,
} from "../types/dto/notificationDto";

export const getNotifications = async (): Promise<NotificationDto> => {
  return withMockFallback<NotificationDto>({
    label: "getNotifications",
    action: async () => {
      const { data } = await ApiClient.get<NotificationDto>(
        ENDPOINTS.NOTIFICATION.BASE
      );
      return NotificationMapper.assertRes(data);
    },
    fallback: () => getMockNotification(),
  });
};

export const markNotificationAsRead = async (
  alertId: string
): Promise<void> => {
  try {
    await ApiClient.patch(ENDPOINTS.NOTIFICATION.MARK_AS_READ(alertId));
  } catch (error) {
    console.warn(
      `[mock:markNotificationAsRead] API 호출 실패, 로컬 상태만 업데이트합니다.`,
      error
    );
  }
};

export const deleteNotification = async (alertId: string): Promise<void> => {
  try {
    await ApiClient.delete(ENDPOINTS.NOTIFICATION.DELETE(alertId));
  } catch (error) {
    console.warn(
      `[mock:deleteNotification] API 호출 실패, 로컬 상태만 업데이트합니다.`,
      error
    );
  }
};
