import { useQuery } from "@tanstack/react-query";
import { notificationApi } from "..";

export function useNotificationSummary() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["notificationSummary"],
    queryFn: notificationApi.getNotificationsSummary,
    staleTime: 1000 * 60 * 5, // 5분간 캐시 유지
    refetchOnWindowFocus: true, // 창 포커스 시 자동 갱신
  });

  return {
    notificationSummary: data ?? null,
    isLoading,
    error: error?.message ?? null,
  };
}
