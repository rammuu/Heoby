import { useQuery } from "@tanstack/react-query";
import { CctvApi } from "../api/cctvApi";

export const CCTV_KEYS = {
  type: ["cctv"] as const,
  totalWorkers: () => [...CCTV_KEYS.type, "totalWorkers"] as const,
};

export const useGetTotalWorkers = () => {
  return useQuery({
    queryKey: CCTV_KEYS.totalWorkers(),
    queryFn: CctvApi.getTotalWorkers,
  });
};
