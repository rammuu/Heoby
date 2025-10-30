import type { Notification } from "@/features/notification/types/notification";
import { BaseBox } from "@/shared/components/Box/BaseBox";
import { Clock, Mail, MailOpen, X } from "lucide-react";
import { useState } from "react";
import { useNotifications } from "../../../features/notification/hooks/useNotifications";

type FilterType = "all" | "emergency" | "warning" | "unread";

export function NotificationsSection() {
  const { notifications, isLoading, error, markAsRead, deleteNotification } =
    useNotifications();

  const [filter, setFilter] = useState<FilterType>("all");
  const [selectedNotification, setSelectedNotification] =
    useState<Notification | null>(null);
  const [showMobileDetail, setShowMobileDetail] = useState(false);

  const filteredNotifications = notifications.filter((n) => {
    if (filter === "all") return true;
    if (filter === "emergency") return n.level === "긴급";
    if (filter === "warning") return n.level === "주의";
    if (filter === "unread") return !n.isRead;
    return true;
  });

  const handleNotificationClick = (notification: Notification) => {
    setSelectedNotification(notification);
    setShowMobileDetail(true);
    if (!notification.isRead) {
      markAsRead(notification.id);
    }
  };

  const handleCloseMobileDetail = () => {
    setShowMobileDetail(false);
  };

  if (isLoading) {
    return (
      <BaseBox title="알림 목록">
        <div className="p-8 text-center text-gray-500">로딩 중...</div>
      </BaseBox>
    );
  }

  if (error) {
    return (
      <BaseBox title="알림 목록">
        <div className="p-8 text-center text-red-500">에러: {error}</div>
      </BaseBox>
    );
  }

  return (
    <div className="w-full">
      <BaseBox title="알림 목록">
        <div className="relative w-full h-full flex flex-col">
          {/* 필터 버튼 */}
          <div className="absolute right-4 top-4 z-10 flex gap-2 flex-wrap">
            <button
              onClick={() => setFilter("all")}
              className={`px-3 py-1.5 text-xs rounded-lg transition ${
                filter === "all"
                  ? "bg-blue-500 text-white"
                  : "bg-white border border-gray-300 hover:bg-gray-50"
              }`}
            >
              전체
            </button>
            <button
              onClick={() => setFilter("emergency")}
              className={`px-3 py-1.5 text-xs rounded-lg transition ${
                filter === "emergency"
                  ? "bg-red-500 text-white"
                  : "bg-white border border-red-300 text-red-600 hover:bg-red-50"
              }`}
            >
              긴급
            </button>
            <button
              onClick={() => setFilter("warning")}
              className={`px-3 py-1.5 text-xs rounded-lg transition ${
                filter === "warning"
                  ? "bg-yellow-500 text-white"
                  : "bg-white border border-yellow-300 text-yellow-600 hover:bg-yellow-50"
              }`}
            >
              주의
            </button>
            <button
              onClick={() => setFilter("unread")}
              className={`px-3 py-1.5 text-xs rounded-lg transition ${
                filter === "unread"
                  ? "bg-blue-500 text-white"
                  : "bg-white border border-blue-300 text-blue-600 hover:bg-blue-50"
              }`}
            >
              읽지 않음
            </button>
          </div>

          {/* 메일 UI 레이아웃 */}
          <div className="flex gap-0 h-[600px] pt-16">
            {/* 왼쪽: 알림 목록 */}
            <div className="w-full md:w-1/2 lg:w-2/5 border-r border-gray-200 overflow-y-auto h-full">
              {filteredNotifications.length === 0 ? (
                <div className="p-8 text-center text-gray-500">
                  <Mail className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                  <p>알림이 없습니다</p>
                </div>
              ) : (
                <div className="divide-y divide-gray-100">
                  {filteredNotifications.map((notification) => (
                    <NotificationListItem
                      key={notification.id}
                      notification={notification}
                      isSelected={selectedNotification?.id === notification.id}
                      onClick={() => handleNotificationClick(notification)}
                    />
                  ))}
                </div>
              )}
            </div>

            {/* 오른쪽: 알림 상세 (데스크탑) */}
            <div className="hidden md:block w-1/2 lg:w-3/5 p-6 overflow-y-auto h-full">
              {selectedNotification ? (
                <NotificationDetail
                  notification={selectedNotification}
                  onMarkAsRead={markAsRead}
                  onDelete={(id) => {
                    deleteNotification(id);
                    setSelectedNotification(null);
                  }}
                />
              ) : (
                <div className="flex items-center justify-center h-full text-gray-400">
                  <div className="text-center">
                    <Mail className="w-16 h-16 mx-auto mb-4" />
                    <p className="text-lg">알림을 선택하세요</p>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* 모바일 상세 오버레이 */}
          {showMobileDetail && selectedNotification && (
            <div className="md:hidden fixed inset-0 bg-white z-50 overflow-y-auto">
              <div className="sticky top-0 bg-white border-b border-gray-200 p-4 flex items-center justify-between">
                <h3 className="font-semibold text-lg">알림 상세</h3>
                <button
                  onClick={handleCloseMobileDetail}
                  className="p-2 hover:bg-gray-100 rounded-lg transition"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="p-4">
                <NotificationDetail
                  notification={selectedNotification}
                  onMarkAsRead={markAsRead}
                  onDelete={(id) => {
                    deleteNotification(id);
                    setSelectedNotification(null);
                    handleCloseMobileDetail();
                  }}
                />
              </div>
            </div>
          )}
        </div>
      </BaseBox>
    </div>
  );
}

/* ====== Sub Components ====== */

interface NotificationListItemProps {
  notification: Notification;
  isSelected: boolean;
  onClick: () => void;
}

function NotificationListItem({
  notification,
  isSelected,
  onClick,
}: NotificationListItemProps) {
  const levelColor = {
    긴급: "bg-red-100 text-red-700 border-red-200",
    주의: "bg-yellow-100 text-yellow-700 border-yellow-200",
    정상: "bg-green-100 text-green-700 border-green-200",
  }[notification.level];

  const categoryIcon = {
    침입자: "👤",
    야생동물: "🦌",
    열사병: "🌡️",
  }[notification.category];

  return (
    <div
      onClick={onClick}
      className={`p-4 cursor-pointer transition hover:bg-gray-50 ${
        isSelected ? "bg-blue-50 border-l-4 border-blue-500" : ""
      } ${!notification.isRead ? "bg-blue-50/30" : ""}`}
    >
      <div className="flex items-start gap-3">
        <div className="pt-1">
          {notification.isRead ? (
            <MailOpen className="w-5 h-5 text-gray-400" />
          ) : (
            <Mail className="w-5 h-5 text-blue-500" />
          )}
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-lg">{categoryIcon}</span>
            <span
              className={`px-2 py-0.5 rounded text-xs font-medium border ${levelColor}`}
            >
              {notification.level}
            </span>
          </div>
          <p
            className={`text-sm ${
              !notification.isRead
                ? "font-semibold text-gray-900"
                : "text-gray-700"
            } truncate`}
          >
            {notification.message}
          </p>
          <div className="flex items-center gap-2 mt-1 text-xs text-gray-500">
            <Clock className="w-3 h-3" />
            <span>{new Date(notification.date).toLocaleString("ko-KR")}</span>
          </div>
        </div>
      </div>
    </div>
  );
}

interface NotificationDetailProps {
  notification: Notification;
  onMarkAsRead: (id: number) => void;
  onDelete: (id: number) => void;
}

function NotificationDetail({
  notification,
  onMarkAsRead,
  onDelete,
}: NotificationDetailProps) {
  const levelStyle = {
    긴급: "bg-red-100 text-red-700 border-red-300",
    주의: "bg-yellow-100 text-yellow-700 border-yellow-300",
    정상: "bg-green-100 text-green-700 border-green-300",
  }[notification.level];

  const categoryIcon = {
    침입자: "👤",
    야생동물: "🦌",
    열사병: "🌡️",
  }[notification.category];

  return (
    <div className="space-y-4">
      {/* 헤더 */}
      <div>
        <div className="flex items-center gap-3 mb-3">
          <span className="text-3xl">{categoryIcon}</span>
          <div>
            <div className="flex items-center gap-2">
              <span
                className={`px-3 py-1 rounded-lg text-sm font-semibold border ${levelStyle}`}
              >
                {notification.level}
              </span>
              <span className="text-sm text-gray-500">
                {notification.category}
              </span>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2 text-sm text-gray-500">
          <Clock className="w-4 h-4" />
          <span>{new Date(notification.date).toLocaleString("ko-KR")}</span>
        </div>
      </div>

      {/* 구분선 */}
      <hr className="border-gray-200" />

      {/* 메시지 내용 */}
      <div>
        <h4 className="font-semibold text-gray-900 mb-2">알림 내용</h4>
        <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
          {notification.message}
        </p>
      </div>

      {/* 이미지 (있으면) */}
      {notification.imageUrl && (
        <div>
          <h4 className="font-semibold text-gray-900 mb-2">첨부 이미지</h4>
          <img
            src={notification.imageUrl}
            alt="알림 이미지"
            className="w-full rounded-lg border border-gray-200"
          />
        </div>
      )}

      {/* 액션 버튼 */}
      <div className="flex gap-2 pt-4 border-t border-gray-200">
        {!notification.isRead && (
          <button
            onClick={() => onMarkAsRead(notification.id)}
            className="flex-1 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition text-sm font-medium"
          >
            읽음 처리
          </button>
        )}
        <button
          onClick={() => {
            if (confirm("이 알림을 삭제하시겠습니까?")) {
              onDelete(notification.id);
            }
          }}
          className="flex-1 px-4 py-2 border border-red-300 text-red-600 rounded-lg hover:bg-red-50 transition text-sm font-medium"
        >
          삭제
        </button>
      </div>
    </div>
  );
}
