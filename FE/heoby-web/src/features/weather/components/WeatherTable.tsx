import { getWeatherIcon } from "@/shared/constants/weather";
import { TableBox } from "../../../shared/components/Box/TableBox";
// import { useHeobyStore } from "../../../store/heobyStore";
import { DUMMY_WEATHER_DATA } from "../dummy/dummy";

export function WeatherTable() {
  // const selectedHeoby = useHeobyStore((state) => state.selectedHeoby);

  const tableHead = (
    <tr>
      {DUMMY_WEATHER_DATA.map((data, index) => (
        <th
          key={index}
          className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
        >
          {data.time.split(":")[0]}시
        </th>
      ))}
    </tr>
  );

  const tableBody = (
    <>
      <tr>
        {DUMMY_WEATHER_DATA.map((data, index) => (
          <td
            key={index}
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
        {DUMMY_WEATHER_DATA.map((data, index) => (
          <td
            key={index}
            className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
          >
            {data.temperature}°
          </td>
        ))}
      </tr>
    </>
  );

  // 선택된 허수아비가 있으면 타이틀에 이름과 현재 날씨 정보 표시
  const title = "날씨 예보";

  return <TableBox title={title} head={tableHead} body={tableBody} />;
}
