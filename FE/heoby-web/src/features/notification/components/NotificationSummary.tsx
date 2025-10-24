import { useNotificationSummary } from "../hooks/useNotificationSummary";

export function NotificationSummary() {
  const { notificationSummary, isLoading, error } = useNotificationSummary();

  if (isLoading) return <p>로딩 중...</p>;
  if (error) return <p>에러: {error}</p>;
  if (!notificationSummary) return null;

  return (
    <ul className="text-[#000000]">
      <li>🔴 긴급: {notificationSummary.EMERGENCY}건</li>
      <li>🟡 주의: {notificationSummary.WARNING}건</li>
      <li>🟢 정상: {notificationSummary.NORMAL}건</li>
    </ul>
  );
}
