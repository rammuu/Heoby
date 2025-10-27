/**
 * Heoby React Query Hooks
 * 허수아비 API를 React Query로 쉽게 사용할 수 있도록 합니다.
 */
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import type {
  CreateHeobyRequest,
  UpdateHeobyRequest,
} from "../api/heobyApi";
import {
  createHeoby,
  deleteHeoby,
  getHeobyDetail,
  getHeobyList,
  getHeobyStatus,
  updateHeoby,
} from "../api/heobyApi";

/**
 * Query Keys
 */
export const HEOBY_KEYS = {
  all: ["heoby"] as const,
  lists: () => [...HEOBY_KEYS.all, "list"] as const,
  list: () => [...HEOBY_KEYS.lists()] as const,
  details: () => [...HEOBY_KEYS.all, "detail"] as const,
  detail: (id: number) => [...HEOBY_KEYS.details(), id] as const,
  status: (id: number) => [...HEOBY_KEYS.all, "status", id] as const,
};

/**
 * 허수아비 목록 조회 Hook
 */
export const useHeobyList = () => {
  return useQuery({
    queryKey: HEOBY_KEYS.list(),
    queryFn: getHeobyList,
  });
};

/**
 * 허수아비 상세 조회 Hook
 */
export const useHeobyDetail = (id: number) => {
  return useQuery({
    queryKey: HEOBY_KEYS.detail(id),
    queryFn: () => getHeobyDetail(id),
    enabled: !!id, // id가 있을 때만 실행
  });
};

/**
 * 허수아비 상태 조회 Hook
 */
export const useHeobyStatus = (id: number) => {
  return useQuery({
    queryKey: HEOBY_KEYS.status(id),
    queryFn: () => getHeobyStatus(id),
    enabled: !!id,
    refetchInterval: 5000, // 5초마다 자동 갱신
  });
};

/**
 * 허수아비 생성 Hook
 */
export const useCreateHeoby = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateHeobyRequest) => createHeoby(data),
    onSuccess: () => {
      // 목록 쿼리 무효화 (자동 재조회)
      queryClient.invalidateQueries({ queryKey: HEOBY_KEYS.lists() });
      toast.success("허수아비가 등록되었습니다.");
    },
    onError: (error) => {
      // 에러는 interceptor에서 자동으로 toast 표시
      console.error("허수아비 생성 실패:", error);
    },
  });
};

/**
 * 허수아비 수정 Hook
 */
export const useUpdateHeoby = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: UpdateHeobyRequest }) =>
      updateHeoby(id, data),
    onSuccess: (_, variables) => {
      // 목록과 상세 쿼리 무효화
      queryClient.invalidateQueries({ queryKey: HEOBY_KEYS.lists() });
      queryClient.invalidateQueries({
        queryKey: HEOBY_KEYS.detail(variables.id),
      });
      toast.success("허수아비 정보가 수정되었습니다.");
    },
    onError: (error) => {
      console.error("허수아비 수정 실패:", error);
    },
  });
};

/**
 * 허수아비 삭제 Hook
 */
export const useDeleteHeoby = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => deleteHeoby(id),
    onSuccess: () => {
      // 목록 쿼리 무효화
      queryClient.invalidateQueries({ queryKey: HEOBY_KEYS.lists() });
      toast.success("허수아비가 삭제되었습니다.");
    },
    onError: (error) => {
      console.error("허수아비 삭제 실패:", error);
    },
  });
};
