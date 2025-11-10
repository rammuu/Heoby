import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { getMockTotalWorkers } from "@/shared/mock/data/cctv.mock";
import { withMockFallback } from "@/shared/mock/fallback";

interface TotalWorkersResponse {
  workers: number;
}

export const CctvApi = {
  /**
   * 작업자 총원 조회
   */
  async getTotalWorkers(): Promise<number> {
    return withMockFallback<number>({
      label: "getTotalWorkers",
      action: async () => {
        const { data } = await ApiClient.get<TotalWorkersResponse>(
          ENDPOINTS.CCTV.WORKERS
        );
        return data.workers;
      },
      fallback: () => getMockTotalWorkers(),
    });
  },
};
