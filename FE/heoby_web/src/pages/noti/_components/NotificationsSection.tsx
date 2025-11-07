import type { NotificationAlert } from "@/features/notification/types/domain/notification";
import { BaseBox } from "@/shared/components/Box/BaseBox";
import { AlertTriangle, Inbox, MailOpen } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import {
  deleteNotification as deleteNotificationApi,
  markNotificationAsRead,
} from "../../../features/notification/api/notificationApi";
import { useNotifications } from "../../../features/notification/hooks/useNotifications";
import { EmptyState } from "./EmptyState";
import { NotificationDetailCard } from "./NotificationDetailCard";
import { NotificationDetailDrawer } from "./NotificationDetailDrawer";
import { NotificationListItem } from "./NotificationListItem";
import { SummarySkeleton } from "./SummarySkeleton";
import type { FilterType } from "./types";

export function NotificationsSection() {
  const { data, isLoading, error } = useNotifications();
  const notifications = data?.alerts ?? [];

  const [filter] = useState<FilterType>("all");
  const [selectedNotification, setSelectedNotification] =
    useState<NotificationAlert | null>(null);
  const [showMobileDetail, setShowMobileDetail] = useState(false);

  const filteredNotifications = useMemo(() => {
    switch (filter) {
      case "emergency":
        return notifications.filter(
          (notification) => notification.level === "긴급"
        );
      case "warning":
        return notifications.filter(
          (notification) => notification.level === "주의"
        );
      case "unread":
        return notifications.filter((notification) => !notification.isRead);
      default:
        return notifications;
    }
  }, [notifications, filter]);

  useEffect(() => {
    if (!filteredNotifications.length) {
      setSelectedNotification(null);
      return;
    }

    if (!selectedNotification) {
      setSelectedNotification(filteredNotifications[0]);
      return;
    }

    const exists = filteredNotifications.some(
      (notification) =>
        notification.alert_uuid === selectedNotification.alert_uuid
    );

    if (!exists) {
      setSelectedNotification(filteredNotifications[0]);
    }
  }, [filteredNotifications, selectedNotification]);

  useEffect(() => {
    if (showMobileDetail && !selectedNotification) {
      setShowMobileDetail(false);
    }
  }, [showMobileDetail, selectedNotification]);

  const markAsRead = async (alertId: string) => {
    try {
      await markNotificationAsRead(alertId);
      setSelectedNotification((previous) => {
        if (previous?.alert_uuid === alertId) {
          return { ...previous, isRead: true };
        }
        return previous;
      });
    } catch (markError) {
      console.error("Failed to mark notification as read:", markError);
    }
  };

  const deleteNotification = async (alertId: string) => {
    try {
      await deleteNotificationApi(alertId);
      setShowMobileDetail(false);
    } catch (deleteError) {
      console.error("Failed to delete notification:", deleteError);
    }
  };

  const handleNotificationClick = (notification: NotificationAlert) => {
    const nextSelection = notification.isRead
      ? notification
      : { ...notification, isRead: true };

    setSelectedNotification(nextSelection);
    setShowMobileDetail(true);

    if (!notification.isRead) {
      void markAsRead(notification.alert_uuid);
    }
  };

  const handleCloseMobileDetail = () => {
    setShowMobileDetail(false);
  };

  if (isLoading) {
    return (
      <section className="flex flex-col gap-6">
        <SummarySkeleton />
        <BaseBox
          title="알림 목록"
          contentClassName="flex-col items-stretch min-h-0"
        >
          <div className="flex flex-1 flex-col gap-3 p-6">
            {["first", "second", "third", "fourth"].map((placeholder) => (
              <div
                key={placeholder}
                className="h-20 rounded-2xl bg-gray-100 animate-pulse"
              />
            ))}
          </div>
        </BaseBox>
      </section>
    );
  }

  if (error) {
    return (
      <BaseBox title="알림 목록">
        <div className="flex flex-1 flex-col items-center justify-center gap-3 p-10 text-center">
          <AlertTriangle className="h-8 w-8 text-red-500" />
          <p className="text-sm font-medium text-gray-700">
            알림을 불러오는 중 문제가 발생했어요.
          </p>
          <p className="text-xs text-gray-500">{error.message}</p>
        </div>
      </BaseBox>
    );
  }

  return (
    <section className="flex flex-col gap-6">
      <div className="grid gap-4 md:grid-cols-[minmax(0,360px)_minmax(0,1fr)]">
        <BaseBox
          title="알림 목록"
          contentClassName="flex-col items-stretch min-h-0"
        >
          <div className="flex w-full flex-col min-h-0">
            <div className="flex-1 overflow-y-auto border-t border-gray-100">
              {filteredNotifications.length === 0 ? (
                <EmptyState
                  icon={<Inbox className="h-6 w-6" />}
                  title="표시할 알림이 없습니다."
                  description="선택한 조건에 해당하는 알림이 없어요."
                />
              ) : (
                <div className="flex flex-col gap-2 px-4 py-4">
                  {filteredNotifications.map((notification) => (
                    <NotificationListItem
                      key={notification.alert_uuid}
                      notification={notification}
                      isSelected={
                        selectedNotification?.alert_uuid ===
                        notification.alert_uuid
                      }
                      onClick={() => handleNotificationClick(notification)}
                    />
                  ))}
                </div>
              )}
            </div>
          </div>
        </BaseBox>

        <div className="hidden md:block">
          <BaseBox
            title="상세 정보"
            contentClassName="flex-col items-stretch min-h-0"
          >
            <div className="flex-1 overflow-y-auto p-6">
              {selectedNotification ? (
                <NotificationDetailCard
                  notification={selectedNotification}
                  onMarkAsRead={markAsRead}
                  onDelete={deleteNotification}
                />
              ) : (
                <EmptyState
                  icon={<MailOpen className="h-6 w-6" />}
                  title="알림을 선택하면 상세 내용을 볼 수 있어요."
                  description="왼쪽 목록에서 확인할 알림을 선택해주세요."
                />
              )}
            </div>
          </BaseBox>
        </div>
      </div>

      {showMobileDetail && selectedNotification && (
        <NotificationDetailDrawer
          notification={selectedNotification}
          onClose={handleCloseMobileDetail}
          onMarkAsRead={markAsRead}
          onDelete={deleteNotification}
        />
      )}
    </section>
  );
}
