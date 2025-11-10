import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { mockUserDto } from "@/shared/mock/data/auth.mock";
import { withMockFallback } from "@/shared/mock/fallback";
import { UserMapper, type GetMeUserDto } from "../type/dto/user.dto";

export interface PatchMeRequest {
  userVillageId?: number;
  username?: string;
}

export const UserApi = {
  async getMe(): Promise<GetMeUserDto> {
    return withMockFallback<GetMeUserDto>({
      label: "getMe",
      action: async () => {
        const { data } = await ApiClient.get(ENDPOINTS.USER.ME);
        return UserMapper.assertDto(data) as GetMeUserDto;
      },
      fallback: () => mockUserDto,
    });
  },

  async deleteMe(): Promise<void> {
    try {
      await ApiClient.delete(ENDPOINTS.USER.ME);
    } catch (error) {
      console.warn(
        "[mock:deleteMe] 서버 요청 실패, 로컬 사용자 상태만 초기화합니다.",
        error
      );
    }
  },

  async patchMe(credentials: PatchMeRequest): Promise<void> {
    try {
      await ApiClient.patch(ENDPOINTS.USER.ME, {
        credentials,
      });
    } catch (error) {
      console.warn(
        "[mock:patchMe] 서버 요청 실패, 로컬 사용자 정보만 수정됩니다.",
        error
      );
    }
  },
};
