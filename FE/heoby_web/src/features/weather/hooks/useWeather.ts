import { useUserStore } from "@/features/auth";
import { useQuery } from "@tanstack/react-query";
import { getWeatherByCrowId } from "../api/weather_api";
import type { Weather } from "../type/domain/weather";
import { WeatherMapper } from "../type/dto/weatherDto";

const WEATHER_KEYS = {
  type: ["weather"] as const,
  base: () => [...WEATHER_KEYS.type, "base"] as const,
};

export const useWeather = (crowId: string) => {
  const role = useUserStore((s) => s.role);

  return useQuery<Weather, Error>({
    queryKey: WEATHER_KEYS.base(),
    queryFn: async () => {
      const res = await getWeatherByCrowId(role!, crowId);

      return WeatherMapper.fromDto(res);
    },
    enabled: !!role,
  });
};
