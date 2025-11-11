import type { USERROLE } from "@/features/auth/type/domain/user.domain";
import ApiClient, { ENDPOINTS } from "@/shared/api/rest";
import { WeatherMapper, type WeatherDto } from "../type/dto/weatherDto";
import type { Location } from "@/shared/types/location";

// 기상청 API 설정
const KMA_API_KEY = import.meta.env.VITE_KMA_API_KEY;
const KMA_BASE_URL = "https://apis.data.go.kr/1360000/VilageFcstInfoService_2.0";

// 개발 환경에서 API 키 확인
if (import.meta.env.DEV) {
  console.log("기상청 API 키 로드 여부:", KMA_API_KEY ? "✅ 로드됨" : "❌ 없음");
}

// 기상청 응답 인터페이스
interface KmaResponse {
  response: {
    header: {
      resultCode: string;
      resultMsg: string;
    };
    body: {
      items: {
        item: Array<{
          category: string;
          fcstDate: string;
          fcstTime: string;
          fcstValue: string;
        }>;
      };
    };
  };
}

// 위경도를 기상청 격자좌표로 변환
const convertToGrid = (lat: number, lon: number) => {
  const RE = 6371.00877; // 지구 반경(km)
  const GRID = 5.0; // 격자 간격(km)
  const SLAT1 = 30.0; // 표준위도1
  const SLAT2 = 60.0; // 표준위도2
  const OLON = 126.0; // 기준점 경도
  const OLAT = 38.0; // 기준점 위도
  const XO = 43; // 기준점 X좌표
  const YO = 136; // 기준점 Y좌표

  const DEGRAD = Math.PI / 180.0;
  const re = RE / GRID;
  const slat1 = SLAT1 * DEGRAD;
  const slat2 = SLAT2 * DEGRAD;
  const olon = OLON * DEGRAD;
  const olat = OLAT * DEGRAD;

  let sn =
    Math.tan(Math.PI * 0.25 + slat2 * 0.5) /
    Math.tan(Math.PI * 0.25 + slat1 * 0.5);
  sn = Math.log(Math.cos(slat1) / Math.cos(slat2)) / Math.log(sn);
  let sf = Math.tan(Math.PI * 0.25 + slat1 * 0.5);
  sf = (Math.pow(sf, sn) * Math.cos(slat1)) / sn;
  let ro = Math.tan(Math.PI * 0.25 + olat * 0.5);
  ro = (re * sf) / Math.pow(ro, sn);

  let ra = Math.tan(Math.PI * 0.25 + lat * DEGRAD * 0.5);
  ra = (re * sf) / Math.pow(ra, sn);
  let theta = lon * DEGRAD - olon;
  if (theta > Math.PI) theta -= 2.0 * Math.PI;
  if (theta < -Math.PI) theta += 2.0 * Math.PI;
  theta *= sn;

  const x = Math.floor(ra * Math.sin(theta) + XO + 0.5);
  const y = Math.floor(ro - ra * Math.cos(theta) + YO + 0.5);

  return { nx: x, ny: y };
};

// 날씨 카테고리 매핑
const getWeatherCondition = (pty: string, sky: string): string => {
  // PTY(강수형태): 0-없음, 1-비, 2-비/눈, 3-눈, 4-소나기
  if (pty !== "0") {
    if (pty === "1" || pty === "4") return "Rain";
    if (pty === "2") return "Sleet";
    if (pty === "3") return "Snow";
  }
  // SKY(하늘상태): 1-맑음, 3-구름많음, 4-흐림
  if (sky === "1") return "Clear";
  if (sky === "3") return "Clouds";
  if (sky === "4") return "Overcast";
  return "Clear";
};

// 풍향 변환 (0~7 -> N, NE, E, SE, S, SW, W, NW)
const convertWindDirection = (vec: number): string => {
  const directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
  const index = Math.round(vec / 45) % 8;
  return directions[index];
};

// 프론트엔드에서 직접 기상청 API 호출
export const getWeatherByLocation = async (
  location: Location
): Promise<WeatherDto> => {
  try {
    const { nx, ny } = convertToGrid(location.lat, location.lon);

    // 현재 날짜와 시간 계산
    const now = new Date();
    const baseDate = now.toISOString().slice(0, 10).replace(/-/g, "");
    const hours = now.getHours();
    // 기상청 API 발표시각: 02:10, 05:10, 08:10, 11:10, 14:10, 17:10, 20:10, 23:10
    const baseTimeList = ["0200", "0500", "0800", "1100", "1400", "1700", "2000", "2300"];
    let baseTime = "0200";
    for (let i = baseTimeList.length - 1; i >= 0; i--) {
      if (hours >= parseInt(baseTimeList[i].slice(0, 2))) {
        baseTime = baseTimeList[i];
        break;
      }
    }

    // 단기예보 조회 - 인코딩하지 않고 직접 URL 생성
    const forecastUrl = `${KMA_BASE_URL}/getVilageFcst?serviceKey=${KMA_API_KEY}&numOfRows=300&pageNo=1&dataType=JSON&base_date=${baseDate}&base_time=${baseTime}&nx=${nx}&ny=${ny}`;

    console.log("기상청 API 호출:", { nx, ny, baseDate, baseTime });
    console.log("요청 URL:", forecastUrl);

    const response = await fetch(forecastUrl);

    if (!response.ok) {
      const errorText = await response.text();
      console.error("기상청 API 오류 응답:", errorText);
      console.error("응답 상태:", response.status);
      console.error("응답 헤더:", Object.fromEntries(response.headers.entries()));

      // 401 에러인 경우 상세한 안내 메시지
      if (response.status === 401) {
        throw new Error(
          "기상청 API 인증 실패 (401): API 키 활성화 대기 중이거나 서비스 신청이 필요합니다. " +
          "공공데이터포털에서 서비스 활용신청 후 1-2시간 대기가 필요할 수 있습니다."
        );
      }

      throw new Error(`기상청 API 호출 실패: ${response.status} - ${errorText.slice(0, 200)}`);
    }

    const data: KmaResponse = await response.json();
    console.log("기상청 API 응답:", data.response.header);

    if (data.response.header.resultCode !== "00") {
      console.error("기상청 API 결과 코드:", data.response.header.resultCode);
      console.error("기상청 API 결과 메시지:", data.response.header.resultMsg);
      throw new Error(`기상청 API 오류: ${data.response.header.resultMsg}`);
    }

    const items = data.response.body.items.item;

    // 시간대별 데이터 그룹화
    const forecastMap = new Map<string, Record<string, string>>();

    items.forEach((item) => {
      const key = `${item.fcstDate}_${item.fcstTime}`;
      if (!forecastMap.has(key)) {
        forecastMap.set(key, {});
      }
      forecastMap.get(key)![item.category] = item.fcstValue;
    });

    // 현재 날씨와 예보 데이터 생성
    const forecasts = Array.from(forecastMap.entries())
      .slice(0, 8)
      .map(([key, values]) => {
        const [date, time] = key.split("_");
        const dateTime = new Date(
          parseInt(date.slice(0, 4)),
          parseInt(date.slice(4, 6)) - 1,
          parseInt(date.slice(6, 8)),
          parseInt(time.slice(0, 2)),
          parseInt(time.slice(2, 4))
        );

        return {
          time: dateTime.toISOString(),
          temperature_c: parseFloat(values.TMP || "0"),
          humidity_pct: parseFloat(values.REH || "0"),
          precip_mm: parseFloat(values.PCP?.replace("강수없음", "0") || "0"),
          wind_ms: parseFloat(values.WSD || "0"),
          wind_dir: convertWindDirection(parseFloat(values.VEC || "0")),
          condition: getWeatherCondition(values.PTY || "0", values.SKY || "1"),
        };
      });

    // 첫 번째 예보를 현재 센서 데이터로 사용
    const currentForecast = forecasts[0] || {
      temperature_c: 0,
      humidity_pct: 0,
    };

    const weatherDto: WeatherDto = {
      location,
      sensor: {
        temperature: currentForecast.temperature_c,
        humidity: currentForecast.humidity_pct,
      },
      weather_forecast: forecasts,
    };

    return WeatherMapper.assertRes(weatherDto);
  } catch (error) {
    console.error("기상청 날씨 정보 조회 실패:", error);
    throw error;
  }
};

// 기존 백엔드 API 호출 (fallback용)
export const getWeatherByCrowId = async (
  role: USERROLE,
  crowId: string
): Promise<WeatherDto> => {
  const { data } = await ApiClient.get(ENDPOINTS.WEATHER[role](crowId));
  return WeatherMapper.assertRes(data);
};
