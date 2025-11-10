import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { getMockHeobyList } from "@/shared/mock/data/heoby.mock";
import { withMockFallback } from "@/shared/mock/fallback";
import { HeobyListMapper, type HeobyListDto } from "../type/dto/heoby.dto";

export const getHeobyList = async (): Promise<HeobyListDto> => {
  return withMockFallback<HeobyListDto>({
    label: "getHeobyList",
    action: async () => {
      const { data } = await ApiClient.get(ENDPOINTS.HEOBY.LIST);
      return HeobyListMapper.assertHeobyListRes(data);
    },
    fallback: () => getMockHeobyList(),
  });
};
