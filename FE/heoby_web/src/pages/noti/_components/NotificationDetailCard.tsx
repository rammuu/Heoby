import type { NotificationAlert } from "@/features/notification/types/domain/notification";
import { Clock, Fingerprint, MapPin, Mail, MailOpen } from "lucide-react";
import { getLevelStyle, getTypeIcon } from "./utils";

interface NotificationDetailProps {
  notification: NotificationAlert;
}

export function NotificationDetailCard({ notification }: NotificationDetailProps) {
  const levelStyle = getLevelStyle(notification.level);
  const isUnread = !notification.isRead;
  const ReadIcon = isUnread ? Mail : MailOpen;

  const lat = notification.location?.lat ?? "-";
  const lon = notification.location?.lon ?? "-";

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-4">
        <div className="flex items-start gap-4">
          <span className="text-4xl">{getTypeIcon(notification.type)}</span>
          <div className="flex flex-1 flex-col gap-2">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`inline-flex items-center rounded-full border px-3 py-1 text-sm font-semibold ${levelStyle.badge}`}
              >
                {notification.level}
              </span>
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-600">
                {notification.type}
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-600">
                <ReadIcon className="h-3.5 w-3.5" />
                {isUnread ? "읽지 않음" : "읽음"}
              </span>
            </div>
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Clock className="h-4 w-4" />
              <span>
                {new Date(notification.occurred_at).toLocaleString("ko-KR")}
              </span>
            </div>
          </div>
        </div>

        <div className="grid gap-3 rounded-2xl border border-gray-100 bg-gray-50/80 p-4 text-sm text-gray-600">
          <div className="flex items-start gap-2">
            <Fingerprint className="h-4 w-4 text-gray-400" />
            <div>
              <p className="text-xs font-semibold tracking-wide text-gray-400">
                허수아비
              </p>
              <p className="font-semibold text-gray-900">
                {notification.heoby_name}
              </p>
              <p className="text-xs text-gray-500">{notification.heoby_uuid}</p>
            </div>
          </div>
          <div className="flex items-start gap-2">
            <MapPin className="h-4 w-4 text-gray-400" />
            <div>
              <p className="text-xs font-semibold tracking-wide text-gray-400">
                위치 좌표
              </p>
              <p className="font-semibold text-gray-900">
                {lat}, {lon}
              </p>
            </div>
          </div>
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
