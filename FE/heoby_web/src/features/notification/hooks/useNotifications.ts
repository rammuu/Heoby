import { useUserStore } from "@/features/auth";
import { useQuery } from "@tanstack/react-query";
import { getNotifications } from "../api/notificationApi";
import type { Notification } from "../types/domain/notification";
import { NotificationMapper } from "../types/dto/notificationDto";

export const NOTIFICATION_KEYS = {
  type: ["notifications"] as const,
  base: () => [...NOTIFICATION_KEYS.type, "base"] as const,
};

export const useNotifications = () => {
  const role = useUserStore((s) => s.role);

  const query = useQuery<Notification, Error>({
    queryKey: NOTIFICATION_KEYS.base(),
    queryFn: async () => {
      const res = await getNotifications(role!);

      return NotificationMapper.fromDto(res);
    },
    enabled: !!role,
  });

  return query;
};
