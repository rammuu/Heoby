import { useUserStore } from "@/features/auth";
import type { USERROLE } from "@/features/auth/type/domain/user.domain";
import { useQuery } from "@tanstack/react-query";
import { CctvApi } from "../api/cctvApi";
import type { TotalWorkersDto } from "../type/dto/cctv.dto";

export const CCTV_KEYS = {
  type: ["cctv"] as const,
  totalWorkers: (role?: USERROLE) =>
    [...CCTV_KEYS.type, "totalWorkers", role] as const,
};

export const useGetTotalWorkers = () => {
  const role = useUserStore((s) => s.role);

  return useQuery<TotalWorkersDto, Error, number>({
    queryKey: CCTV_KEYS.totalWorkers(role!),
    queryFn: () => CctvApi.getTotalWorkers(role!),
    select: (data) => data.workers,
    enabled: !!role,
  });
};
