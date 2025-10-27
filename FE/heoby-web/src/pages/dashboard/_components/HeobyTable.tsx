import { DUMMY_HEOBY_DATA } from "../../../features/heoby/dummy/dummy";
import { TableBox } from "../../../shared/components/Box/TableBox";
import { useHeobyStore } from "../../../store/heobyStore";

export function HeobyTable() {
  const setSelectedHeoby = useHeobyStore((state) => state.setSelectedHeoby);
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
        업데이트
      </th>
    </tr>
  );

  const tableBody = (
    <>
      {DUMMY_HEOBY_DATA.map((data, index) => (
        <tr
          key={index}
          onClick={() => setSelectedHeoby(data)}
          className="cursor-pointer hover:bg-gray-100 transition-colors"
        >
          <td className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
            {data.name}
          </td>
          <td className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
            {data.status}
          </td>
          <td className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
            {data.master}
          </td>
          <td className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
            {data.updatedAt.getDate()}-{data.updatedAt.getHours()}:
            {data.updatedAt.getMinutes()}
          </td>
        </tr>
      ))}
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
