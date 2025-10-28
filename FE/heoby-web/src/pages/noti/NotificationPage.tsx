import { AlertCircle, AlertTriangle, CheckCircle, Mail } from "lucide-react";
import { useNotifications } from "../../features/notification/hooks/useNotifications";
import { StatsBar } from "../../shared/components/Box/StatsBar";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { NotificationsSection } from "./_components/NotificationsSection";

export function NotificationPage() {
  const { notifications } = useNotifications();

  const stats = {
    emergency: notifications.filter((n) => n.level === "긴급").length,
    warning: notifications.filter((n) => n.level === "주의").length,
    normal: notifications.filter((n) => n.level === "정상").length,
    unread: notifications.filter((n) => !n.isRead).length,
  };

  const statsItems = [
    {
      icon: AlertCircle,
      label: "긴급",
      value: stats.emergency,
      color: "red" as const,
    },
    {
      icon: AlertTriangle,
      label: "주의",
      value: stats.warning,
      color: "yellow" as const,
    },
    {
      icon: CheckCircle,
      label: "정상",
      value: stats.normal,
      color: "green" as const,
    },
    {
      icon: Mail,
      label: "읽지 않음",
      value: stats.unread,
      color: "blue" as const,
    },
  ];

  return (
    <BaseLayout>
      <div className="flex flex-col gap-4 my-4">
        {/* 통계 섹션 */}
        <StatsBar items={statsItems} />
        {/* 알림 목록 섹션 */}
        <NotificationsSection />
      </div>
    </BaseLayout>
  );
}
