import { useQuery } from "@tanstack/react-query";
import { getWeatherByLocation } from "../api/weather_api";
import type { Weather } from "../type/domain/weather";
import { WeatherMapper } from "../type/dto/weatherDto";
import type { Location } from "@/shared/types/location";

const WEATHER_KEYS = {
  type: ["weather"] as const,
  byLocation: (lat: number, lon: number) =>
    [...WEATHER_KEYS.type, "location", lat, lon] as const,
};

export const useWeather = (location: Location | null) => {
  return useQuery<Weather, Error>({
    queryKey: location
      ? WEATHER_KEYS.byLocation(location.lat, location.lon)
      : ["weather", "null"],
    queryFn: async () => {
      if (!location) {
        throw new Error("위치 정보가 없습니다");
      }

      const res = await getWeatherByLocation(location);
      return WeatherMapper.fromDto(res);
    },
    enabled: !!location,
    staleTime: 1000 * 60 * 10, // 10분 캐싱
    gcTime: 1000 * 60 * 30, // 30분 가비지 컬렉션
  });
};
