import { TableBox } from "../../../shared/components/Box/TableBox";
import { DUMMY_WEATHER_DATA } from "../dummy/dummy";

export function WeatherTable() {
  const tableHead = (
    <tr>
      {DUMMY_WEATHER_DATA.map((data, index) => (
        <th key={index} className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
          {data.time.split(":")[0]}시
        </th>
      ))}
    </tr>
  );

  const tableBody = (
    <>
      <tr>
        {DUMMY_WEATHER_DATA.map((data, index) => (
          <td key={index} className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
            {data.condition}
          </td>
        ))}
      </tr>
      <tr>
        {DUMMY_WEATHER_DATA.map((data, index) => (
          <td key={index} className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
            {data.temperature}°
          </td>
        ))}
      </tr>
    </>
  );

  return <TableBox title="날씨 예보" head={tableHead} body={tableBody} />;
}
