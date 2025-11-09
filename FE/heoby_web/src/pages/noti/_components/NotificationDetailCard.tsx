import type { NotificationAlert } from "@/features/notification/types/domain/notification";
import { Clock } from "lucide-react";
import { getLevelStyle, getTypeIcon } from "./utils";

interface NotificationDetailProps {
  notification: NotificationAlert;
  onMarkAsRead?: (id: string) => void;
  onDelete?: (id: string) => void;
}

export function NotificationDetailCard({
  notification,
}: NotificationDetailProps) {
  const levelStyle = getLevelStyle(notification.level);

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-3">
        <div className="flex items-center gap-3">
          <span className="text-4xl">{getTypeIcon(notification.type)}</span>
          <div className="flex flex-col gap-1">
            <span
              className={`inline-flex items-center rounded-full border px-3 py-1 text-sm font-semibold ${levelStyle.badge}`}
            >
              {notification.level}
            </span>
            <span className="text-sm text-gray-500">{notification.type}</span>
          </div>
        </div>
        <div className="flex items-center gap-2 text-sm text-gray-500">
          <Clock className="h-4 w-4" />
          <span>
            {new Date(notification.occurred_at).toLocaleString("ko-KR")}
          </span>
        </div>
      </div>

      <div className="space-y-2">
        <h4 className="text-sm font-semibold text-gray-900">알림 내용</h4>
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-gray-700">
          {notification.message}
        </p>
      </div>

      {notification.snapshot_url ? (
        <div className="space-y-2">
          <h4 className="text-sm font-semibold text-gray-900">첨부 이미지</h4>
          <img
            src={notification.snapshot_url}
            alt="알림 첨부 이미지"
            className="w-full rounded-xl border border-gray-200"
          />
        </div>
      ) : null}
    </div>
  );
}
