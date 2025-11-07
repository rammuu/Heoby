import ApiClient, { ENDPOINTS } from "@/shared/api/rest";

interface TotalWorkersResponse {
  workers: number;
}

export const CctvApi = {
  /**
   * 작업자 총원 조회
   */
  async getTotalWorkers(): Promise<number> {
    const { data } = await ApiClient.get<TotalWorkersResponse>(
      ENDPOINTS.CCTV.WORKERS
    );

    return data.workers;
  },
};
