/**
 * Heoby API
 * 허수아비 관련 API 호출을 담당합니다.
 */
import { apiClient, ENDPOINTS } from "../../../api/rest";
import { DUMMY_HEOBY_DATA } from "../dummy/dummy";
import type { HeobyType } from "../type/heoby";

/**
 * API Request/Response 타입 정의
 */

// 허수아비 생성 요청
export interface CreateHeobyRequest {
  master: string;
  name: string;
  latitude: number;
  longitude: number;
  camera?: boolean;
  heatDetection?: boolean;
  voice?: boolean;
}

// 허수아비 수정 요청
export interface UpdateHeobyRequest {
  master?: string;
  name?: string;
  latitude?: number;
  longitude?: number;
  camera?: boolean;
  heatDetection?: boolean;
  voice?: boolean;
}

// 허수아비 목록 응답
export interface HeobyListResponse {
  data: HeobyType[];
  total: number;
}

/**
 * API 함수
 */

/**
 * 허수아비 목록 조회
 * API 호출 실패 시 더미 데이터 반환 (개발 환경 폴백)
 */
export const getHeobyList = async (): Promise<HeobyType[]> => {
  try {
    const response = await apiClient.get<HeobyType[]>(ENDPOINTS.HEOBY.LIST);
    return response.data;
  } catch (_error) {
    return DUMMY_HEOBY_DATA;
  }
};

/**
 * 허수아비 상세 조회
 */
export const getHeobyDetail = async (id: number): Promise<HeobyType> => {
  const response = await apiClient.get<HeobyType>(ENDPOINTS.HEOBY.DETAIL(id));
  return response.data;
};

/**
 * 허수아비 생성
 */
export const createHeoby = async (
  data: CreateHeobyRequest
): Promise<HeobyType> => {
  const response = await apiClient.post<HeobyType>(
    ENDPOINTS.HEOBY.CREATE,
    data
  );
  return response.data;
};

/**
 * 허수아비 수정
 */
export const updateHeoby = async (
  id: number,
  data: UpdateHeobyRequest
): Promise<HeobyType> => {
  const response = await apiClient.put<HeobyType>(
    ENDPOINTS.HEOBY.UPDATE(id),
    data
  );
  return response.data;
};

/**
 * 허수아비 삭제
 */
export const deleteHeoby = async (id: number): Promise<void> => {
  await apiClient.delete(ENDPOINTS.HEOBY.DELETE(id));
};

/**
 * 허수아비 상태 조회
 */
export const getHeobyStatus = async (
  id: number
): Promise<{ status: HeobyType["status"]; battery: number }> => {
  const response = await apiClient.get<{
    status: HeobyType["status"];
    battery: number;
  }>(ENDPOINTS.HEOBY.STATUS(id));
  return response.data;
};
