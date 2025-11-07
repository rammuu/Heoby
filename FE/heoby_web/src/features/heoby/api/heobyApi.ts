import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { HeobyListMapper, type HeobyListDto } from "../type/dto/heoby.dto";

export const getHeobyList = async (): Promise<HeobyListDto> => {
  const { data } = await ApiClient.get(ENDPOINTS.HEOBY.LIST);
  return HeobyListMapper.assertHeobyListRes(data);
};
