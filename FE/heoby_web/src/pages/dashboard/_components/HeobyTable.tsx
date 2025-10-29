import { useHeobyList } from "../../../features/heoby/hooks/useHeoby";
import { TableBox } from "../../../shared/components/Box/TableBox";
import { useHeobyStore } from "../../../store/heobyStore";

export function HeobyTable() {
  const setSelectedHeoby = useHeobyStore((state) => state.setSelectedHeoby);
  const { data: heobyList, isLoading } = useHeobyList();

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

  const tableBody = isLoading ? (
    <tr>
      <td colSpan={4} className="px-2 py-8 text-center text-sm text-gray-500">
        로딩 중...
      </td>
    </tr>
  ) : !heobyList || heobyList.length === 0 ? (
    <tr>
      <td colSpan={4} className="px-2 py-8 text-center text-sm text-gray-500">
        등록된 허수아비가 없습니다.
      </td>
    </tr>
  ) : (
    <>
      {heobyList.map((data) => (
        <tr
          key={data.id}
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
            {new Date(data.updatedAt).toLocaleDateString("ko-KR", {
              month: "short",
              day: "numeric",
              hour: "2-digit",
              minute: "2-digit",
            })}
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
