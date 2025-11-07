import { useHeobyList } from "@/features/heoby/hooks/useHeoby";
import { Loading } from "@/shared/components/Loading/Loading";
import { useHeobyStore } from "../../../features/heoby/store/heobyStore";
import type { Heoby } from "../../../features/heoby/type/domain/heoby.domain";
import { TableBox } from "../../../shared/components/Box/TableBox";

export function HeobyTable() {
  const { isLoading } = useHeobyList();
  const selectedHeoby = useHeobyStore((state) => state.selectedHeoby);
  const setSelectedHeoby = useHeobyStore((state) => state.setSelectedHeoby);
  const { heobyList } = useHeobyStore();

  const tableHead = (
    <tr>
      <th className="border-b border-gray-200 px-2 py-3 text-center text-sm md:text-base">
        이름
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
        <Loading />
      </td>
    </tr>
  ) : !heobyList ? (
    <tr>
      <td colSpan={4} className="px-2 py-8 text-center text-sm text-gray-500">
        등록된 허수아비가 없습니다.
      </td>
    </tr>
  ) : (
    <>
      {heobyList.my.map((data) => (
        <HeobyRow
          key={data.uuid}
          data={data}
          isMy={true}
          isSelected={selectedHeoby?.uuid === data.uuid}
          onClick={() => setSelectedHeoby(data)}
        />
      ))}
      {heobyList.other.map((data) => (
        <HeobyRow
          key={data.uuid}
          data={data}
          isMy={false}
          isSelected={selectedHeoby?.uuid === data.uuid}
          onClick={() => setSelectedHeoby(data)}
        />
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

interface HeobyRowProps {
  data: Heoby;
  isMy: boolean;
  isSelected: boolean;
  onClick: () => void;
}

function HeobyRow({ data, isMy, isSelected, onClick }: HeobyRowProps) {
  const getRowClassName = () => {
    const base = "cursor-pointer transition-colors border-b border-gray-200";

    if (isSelected) {
      return `${base} bg-blue-100 hover:bg-blue-200`;
    }

    if (isMy) {
      return `${base} bg-white hover:bg-gray-50`;
    }

    return `${base} bg-gray-50 hover:bg-gray-100`;
  };

  return (
    <tr onClick={onClick} className={getRowClassName()}>
      <td className="px-2 py-3 text-center text-sm md:text-base">
        {data.name}
      </td>
      <td className="px-2 py-3 text-center text-sm md:text-base">
        {data.status}
      </td>
      <td className="px-2 py-3 text-center text-sm md:text-base">
        {data.owner_name}
      </td>
      <td className="px-2 py-3 text-center text-sm md:text-base">
        {getRelativeTime(data.updated_at)}
      </td>
    </tr>
  );
}

function getRelativeTime(date: Date | string) {
  const d = new Date(date);
  const diff = (Date.now() - d.getTime()) / 1000; // 초 단위

  if (diff < 60) return `${Math.floor(diff)}초 전`;
  if (diff < 3600) return `${Math.floor(diff / 60)}분 전`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}시간 전`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}일 전`;
  if (diff < 2419200) return `${Math.floor(diff / 604800)}주 전`;
  if (diff < 29030400) return `${Math.floor(diff / 2419200)}개월 전`;
  return `${Math.floor(diff / 29030400)}년 전`;
}
