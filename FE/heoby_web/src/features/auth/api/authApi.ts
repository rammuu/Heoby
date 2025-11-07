import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import {
  LoginMapper,
  type LoginReqDto,
  type LoginResDto,
} from "../type/dto/login.dto";
import type { LogoutReqDto } from "../type/dto/logout.dto";
import {
  RefreshMapper,
  type RefreshReqDto,
  type RefreshResDto,
} from "../type/dto/refresh.dto";

export const AuthApi = {
  async login(credentials: LoginReqDto): Promise<LoginResDto> {
    const { data } = await ApiClient.post(ENDPOINTS.AUTH.LOGIN, credentials);
    return LoginMapper.assertRes(data);
  },

  async logout(credentials: LogoutReqDto): Promise<void> {
    await ApiClient.post(ENDPOINTS.AUTH.LOGOUT, credentials);
  },

  async refresh(credentials: RefreshReqDto): Promise<RefreshResDto> {
    const { data } = await ApiClient.post(ENDPOINTS.AUTH.REFRESH, credentials);
    return RefreshMapper.assertRes(data);
  },
};
