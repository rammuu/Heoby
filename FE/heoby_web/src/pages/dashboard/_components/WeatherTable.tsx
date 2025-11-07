import { useHeobyStore } from "@/features/heoby/store/heobyStore";
import { useWeather } from "@/features/weather/hooks/useWeather";
import { Loading } from "@/shared/components/Loading/Loading";
import { getWeatherIcon } from "@/shared/constants/weather";
import { TableBox } from "../../../shared/components/Box/TableBox";

export function WeatherTable() {
  const selectedHeoby = useHeobyStore((state) => state.selectedHeoby);
  const { data, isLoading, error } = useWeather(selectedHeoby?.uuid || "");

  const filteredData =
    data?.weather_forecast
      ?.slice(0, 12)
      .filter((_, index) => index % 2 === 0) || [];

  const tableHead = (
    <tr>
      {filteredData.map((forecast, index) => (
        <th
          key={index}
          className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
        >
          {forecast.time.getHours()}시
        </th>
      ))}
    </tr>
  );

  const tableBody = (
    <>
      {!selectedHeoby && (
        <tr>
          <td colSpan={filteredData.length} className="text-center py-4">
            허수아비를 선택해주세요.
          </td>
        </tr>
      )}
      {isLoading && (
        <tr>
          <td colSpan={filteredData.length} className="text-center py-4 ">
            <Loading />
          </td>
        </tr>
      )}
      {error && (
        <tr>
          <td
            colSpan={filteredData.length}
            className="text-center py-4 text-red-500"
          >
            에러: {error.message}
          </td>
        </tr>
      )}
      {!isLoading && !error && selectedHeoby && !data && (
        <tr>
          <td colSpan={filteredData.length} className="text-center py-4">
            데이터가 없습니다.
          </td>
        </tr>
      )}

      {/* 정상 데이터가 있을 때만 테이블 렌더링 */}
      {!isLoading && !error && selectedHeoby && data && (
        <>
          <tr>
            {filteredData.map((data, index) => (
              <td
                key={`icon-${index}`}
                className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
              >
                <img
                  src={getWeatherIcon(data.condition)}
                  alt=""
                  className="w-8 h-8 mx-auto"
                />
              </td>
            ))}
          </tr>
          <tr>
            {filteredData.map((data, index) => (
              <td
                key={`temp-${index}`}
                className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
              >
                {data.temperature_c}°
              </td>
            ))}
          </tr>
        </>
      )}
    </>
  );

  // 선택된 허수아비가 있으면 타이틀에 이름과 현재 날씨 정보 표시
  const title = `날씨 예보${selectedHeoby ? ` - ${selectedHeoby.name}` : ""}`;

  return <TableBox title={title} head={tableHead} body={tableBody} />;
}
