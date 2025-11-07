import { useAuthStore } from "@/features/auth/store/authStore";
import { useUserStore } from "@/features/auth/store/userStore";
import { useMutation, useQuery } from "@tanstack/react-query";
import { UserApi, type PatchMeRequest } from "../api/userApi";
import { UserMapper } from "../type/dto/user.dto";

export const USER_KEY = {
  type: ["user"] as const,
  get: () => [...USER_KEY.type, "get"] as const,
  delete: () => [...USER_KEY.type, "delete"] as const,
  patch: () => [...USER_KEY.type, "patch"] as const,
};

export const useGetUser = () => {
  const accessToken = useAuthStore((state) => state.accessToken);

  return useQuery({
    queryKey: USER_KEY.get(),
    queryFn: async () => {
      const data = await UserApi.getMe();
      useUserStore.getState().setUser(UserMapper.fromDto(data));

      return data;
    },
    enabled: !!accessToken, // 액세스 토큰이 있을 때만 실행
  });
};

export const useDeleteUser = () => {
  return useMutation<void, Error>({
    mutationKey: USER_KEY.delete(),
    mutationFn: UserApi.deleteMe,
  });
};

export const usePatchUser = () => {
  return useMutation<void, Error, PatchMeRequest>({
    mutationKey: USER_KEY.patch(),
    mutationFn: UserApi.patchMe,
  });
};
