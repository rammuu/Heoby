import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { NotificationsSection } from "./_components/NotificationsSection";

export function NotificationPage() {
  return (
    <BaseLayout>
      <section className="flex flex-col gap-6 py-8">
        <NotificationsSection />
      </section>
    </BaseLayout>
  );
}
