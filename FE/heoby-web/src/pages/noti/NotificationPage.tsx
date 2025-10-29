import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { NotificationsSection } from "./_components/NotificationsSection";

export function NotificationPage() {
  return (
    <BaseLayout>
      <div className="flex flex-col gap-4 my-4">
        {/* 알림 목록 섹션 */}
        <NotificationsSection />
      </div>
    </BaseLayout>
  );
}
