import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { WeatherMapper, type WeatherDto } from "../type/dto/weatherDto";

export const getWeatherByCrowId = async (
  crowId: string
): Promise<WeatherDto> => {
  const { data } = await ApiClient.get(ENDPOINTS.WEATHER.FORECAST(crowId));

  return WeatherMapper.assertRes(data);
};
