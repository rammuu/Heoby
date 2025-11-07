import type { NotificationAlert } from "@/features/notification/types/domain/notification";
import { Clock, Mail } from "lucide-react";
import { getLevelStyle, getTypeIcon } from "./utils";

interface NotificationListItemProps {
  notification: NotificationAlert;
  isSelected: boolean;
  onClick: () => void;
}

export function NotificationListItem({
  notification,
  isSelected,
  onClick,
}: NotificationListItemProps) {
  const levelStyle = getLevelStyle(notification.level);
  const isUnread = !notification.isRead;

  return (
    <button
      type="button"
      onClick={onClick}
      className={`flex w-full flex-col gap-3 rounded-2xl border px-4 py-4 text-left transition ${
        isSelected
          ? "border-blue-400 bg-blue-50 shadow-sm"
          : "border-transparent bg-white hover:border-blue-200 hover:bg-blue-50/50"
      } ${isUnread ? "ring-1 ring-blue-100" : ""}`}
    >
      <div className="flex items-start gap-3">
        <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-100 text-lg">
          {getTypeIcon(notification.type)}
        </span>
        <div className="min-w-0 flex-1 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${levelStyle.badge}`}
            >
              {notification.level}
            </span>
            <span className="text-xs text-gray-400">{notification.type}</span>
            {isUnread ? (
              <span className="inline-flex items-center gap-1 rounded-full bg-blue-100 px-2 py-0.5 text-[11px] font-medium text-blue-600">
                <Mail className="h-3 w-3" />새 알림
              </span>
            ) : null}
          </div>
          <p
            className={`text-sm leading-5 break-words ${
              isUnread ? "font-semibold text-gray-900" : "text-gray-600"
            }`}
          >
            {notification.message}
          </p>
          <div className="flex items-center gap-2 text-xs text-gray-400">
            <Clock className="h-3.5 w-3.5" />
            <span>
              {new Date(notification.occurred_at).toLocaleString("ko-KR")}
            </span>
          </div>
        </div>
      </div>
    </button>
  );
}
