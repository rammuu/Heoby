import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { getMockWeather } from "@/shared/mock/data/weather.mock";
import { withMockFallback } from "@/shared/mock/fallback";
import { WeatherMapper, type WeatherDto } from "../type/dto/weatherDto";

export const getWeatherByCrowId = async (
  crowId: string
): Promise<WeatherDto> => {
  return withMockFallback<WeatherDto>({
    label: "getWeatherByCrowId",
    action: async () => {
      const { data } = await ApiClient.get(ENDPOINTS.WEATHER.FORECAST(crowId));
      return WeatherMapper.assertRes(data);
    },
    fallback: () => getMockWeather(crowId),
  });
};
