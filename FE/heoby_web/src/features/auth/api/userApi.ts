import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { UserMapper, type GetMeUserDto } from "../type/dto/user.dto";

export interface PatchMeRequest {
  userVillageId?: number;
  username?: string;
}

export const UserApi = {
  async getMe(): Promise<GetMeUserDto> {
    const { data } = await ApiClient.get(ENDPOINTS.USER.ME);
    return UserMapper.assertDto(data) as GetMeUserDto;
  },

  async deleteMe(): Promise<void> {
    await ApiClient.delete(ENDPOINTS.USER.ME);
  },

  async patchMe(credentials: PatchMeRequest): Promise<void> {
    await ApiClient.patch(ENDPOINTS.USER.ME, {
      credentials,
    });
  },
};
