import { DUMMY_HEOBY_DATA } from "../../../features/heoby/dummy/dummy";
import { TableBox } from "../../../shared/components/Box/TableBox";

export function HeobyTable() {
  const tableHead = (
    <tr>
      <th className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
        허수아비 이름
      </th>
      <th className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
        상태
      </th>
      <th className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
        주인
      </th>
      <th className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
        마지막
      </th>
    </tr>
  );

  const tableBody = (
    <>
      <tr>
        {DUMMY_HEOBY_DATA.map((data, index) => (
          <td
            key={index}
            className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
          >
            {data.name}
          </td>
        ))}
      </tr>
      <tr>
        {DUMMY_HEOBY_DATA.map((data, index) => (
          <td
            key={index}
            className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
          >
            {data.status}
          </td>
        ))}
      </tr>{" "}
      <tr>
        {DUMMY_HEOBY_DATA.map((data, index) => (
          <td
            key={index}
            className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
          >
            {data.status}
          </td>
        ))}
      </tr>{" "}
      <tr>
        {DUMMY_HEOBY_DATA.map((data, index) => (
          <td
            key={index}
            className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base"
          >
            {data.status}
          </td>
        ))}
      </tr>
    </>
  );

  return (
    <TableBox
      title="허수아비 목록"
      head={tableHead}
      body={tableBody}
    ></TableBox>
  );
}
