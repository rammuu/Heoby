import { BaseBox } from "@/shared/components/Box/BaseBox";
import { useNotificationSummary } from "../../../features/notification/hooks/useNotificationSummary";

export function NotificationSummary() {
  const { notificationSummary, isLoading, error } = useNotificationSummary();
  if (isLoading) return <p>로딩 중...</p>;
  if (error) return <p>에러: {error}</p>;
  if (!notificationSummary) return null;

  const emergency = notificationSummary.EMERGENCY ?? 0;
  const warning = notificationSummary.WARNING ?? 0;
  const total = emergency + warning;

  return (
    <BaseBox title="알림">
      <div className="p-4 w-full">
        {/* 빈 상태 */}
        {total === 0 ? (
          <EmptyState />
        ) : (
          <div className="flex justify-around">
            <AlertCard
              label="긴급"
              count={emergency}
              accent="red"
              subtitle=""
              icon="🔴"
            />
            <AlertCard
              label="주의"
              count={warning}
              accent="amber"
              subtitle=""
              icon="🟡"
            />
          </div>
        )}
      </div>
    </BaseBox>
  );
}

/* ====== Sub Components ====== */

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center text-center rounded-2xl border border-dashed border-gray-200 bg-gray-50 py-10">
      <div className="mb-2 text-3xl">🔔</div>
      <p className="text-gray-700 font-medium">새 알림이 없어요</p>
      <p className="text-gray-500 text-sm mt-1">
        긴급/주의 알림이 도착하면 여기에서 확인할 수 있어요.
      </p>
    </div>
  );
}

function AlertCard({
  label,
  count,
  accent,
  subtitle,
  icon,
}: {
  label: string;
  count: number;
  accent: "red" | "amber";
  subtitle: string;
  icon: string;
}) {
  const has = count > 0;

  const tone = has
    ? accent === "red"
      ? "bg-red-50 border-red-200"
      : "bg-amber-50 border-amber-200"
    : "bg-gray-50 border-gray-200 opacity-70";

  const chip = has
    ? accent === "red"
      ? "bg-red-100 text-red-700"
      : "bg-amber-100 text-amber-700"
    : "bg-gray-100 text-gray-500";

  const dot = has
    ? accent === "red"
      ? "bg-red-500"
      : "bg-amber-500"
    : "bg-gray-300";

  return (
    <div
      className={`rounded-2xl border ${tone} p-4 flex items-start justify-between`}
      aria-live="polite"
    >
      <div>
        <div className="flex items-center gap-2">
          <span className="text-xl">{icon}</span>
          <h4 className="font-semibold text-gray-900">{label}</h4>
        </div>
        <p className="text-sm text-gray-600 mt-1">{subtitle}</p>

        <div className="mt-3 inline-flex items-center gap-2">
          <span
            className={`px-2 py-1 rounded-full text-sm font-medium ${chip}`}
          >
            {count}건
          </span>
          <span
            className={`inline-block h-2 w-2 rounded-full ${dot} ${
              has ? "animate-pulse" : ""
            }`}
          />
        </div>
      </div>

      {/* 우측 액션 자리 (필요시 링크/버튼 달기) */}
      {/* <button className="text-sm text-gray-600 hover:underline">전체 보기</button> */}
    </div>
  );
}
