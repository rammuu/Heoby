export interface WeatherType {
  time: string;
  temperature: number; // 섭씨
  humidity: number; // 백분율
  precipitationProbability: number; // 백분율
  windSpeed: number; // m/s
  condition: string; // 예: "맑음", "흐림", "비"
}
