import { NotificationList } from "../../features/notification/components/NotificationList";
import { useNotifications } from "../../features/notification/hooks/useNotifications";
import { BaseBox } from "../../shared/components/Box/BaseBox";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { StatsBar } from "../../shared/components/Box/StatsBar";
import { AlertCircle, AlertTriangle, CheckCircle, Mail } from "lucide-react";
import { useState } from "react";

type FilterType = "all" | "emergency" | "warning" | "unread";

export function NotificationPage() {
  const {
    notifications,
    isLoading,
    error,
    markAsRead,
    deleteNotification,
    markAllAsRead,
  } = useNotifications();

  const [filter, setFilter] = useState<FilterType>("all");

  const stats = {
    emergency: notifications.filter((n) => n.level === "긴급").length,
    warning: notifications.filter((n) => n.level === "주의").length,
    normal: notifications.filter((n) => n.level === "정상").length,
    unread: notifications.filter((n) => !n.isRead).length,
  };

  const filteredNotifications = notifications.filter((n) => {
    if (filter === "all") return true;
    if (filter === "emergency") return n.level === "긴급";
    if (filter === "warning") return n.level === "주의";
    if (filter === "unread") return !n.isRead;
    return true;
  });

  const statsItems = [
    { icon: AlertCircle, label: "긴급", value: stats.emergency, color: "red" as const },
    { icon: AlertTriangle, label: "주의", value: stats.warning, color: "yellow" as const },
    { icon: CheckCircle, label: "정상", value: stats.normal, color: "green" as const },
    { icon: Mail, label: "읽지 않음", value: stats.unread, color: "blue" as const },
  ];

  return (
    <BaseLayout>
      <div className="flex flex-col gap-4 my-4">
        {/* 통계 섹션 */}
        <StatsBar items={statsItems} />

        {/* 알림 목록 섹션 */}
        <div className="w-full">
          <BaseBox title="알림 목록">
            <div className="relative">
              {/* 필터 버튼 */}
              <div className="absolute right-4 top-4 z-10 flex gap-2 flex-wrap">
                <button
                  onClick={() => setFilter("all")}
                  className={`px-4 py-2 text-sm rounded-lg transition ${
                    filter === "all"
                      ? "bg-blue-500 text-white"
                      : "bg-white border border-gray-300 hover:bg-gray-50"
                  }`}
                >
                  전체
                </button>
                <button
                  onClick={() => setFilter("emergency")}
                  className={`px-4 py-2 text-sm rounded-lg transition ${
                    filter === "emergency"
                      ? "bg-red-500 text-white"
                      : "bg-white border border-red-300 text-red-600 hover:bg-red-50"
                  }`}
                >
                  긴급
                </button>
                <button
                  onClick={() => setFilter("warning")}
                  className={`px-4 py-2 text-sm rounded-lg transition ${
                    filter === "warning"
                      ? "bg-yellow-500 text-white"
                      : "bg-white border border-yellow-300 text-yellow-600 hover:bg-yellow-50"
                  }`}
                >
                  주의
                </button>
                <button
                  onClick={() => setFilter("unread")}
                  className={`px-4 py-2 text-sm rounded-lg transition ${
                    filter === "unread"
                      ? "bg-blue-500 text-white"
                      : "bg-white border border-blue-300 text-blue-600 hover:bg-blue-50"
                  }`}
                >
                  읽지 않음
                </button>
              </div>

              {/* 알림 리스트 */}
              <div className="pt-16">
                <NotificationList
                  notifications={filteredNotifications}
                  onMarkAsRead={markAsRead}
                  onDelete={deleteNotification}
                  onMarkAllAsRead={markAllAsRead}
                  isLoading={isLoading}
                  error={error}
                />
              </div>
            </div>
          </BaseBox>
        </div>
      </div>
    </BaseLayout>
  );
}
