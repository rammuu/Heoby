import type { WeatherType } from "../type/weather";

export const DUMMY_WEATHER_DATA: WeatherType[] = [
  {
    time: "08:00",
    temperature: 15.2,
    humidity: 75,
    precipitationProbability: 10,
    windSpeed: 1.8,
    condition: "맑음",
  },
  {
    time: "10:00",
    temperature: 18.7,
    humidity: 68,
    precipitationProbability: 0,
    windSpeed: 2.1,
    condition: "구름 조금",
  },
  {
    time: "12:00",
    temperature: 21.4,
    humidity: 60,
    precipitationProbability: 10,
    windSpeed: 2.5,
    condition: "맑음",
  },
  {
    time: "14:00",
    temperature: 22.1,
    humidity: 58,
    precipitationProbability: 20,
    windSpeed: 3.2,
    condition: "구름 많음",
  },
  {
    time: "16:00",
    temperature: 20.3,
    humidity: 65,
    precipitationProbability: 40,
    windSpeed: 3.8,
    condition: "흐림",
  },
  {
    time: "18:00",
    temperature: 18.0,
    humidity: 72,
    precipitationProbability: 70,
    windSpeed: 4.0,
    condition: "비",
  },
];
