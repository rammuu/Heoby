import Map from "../../features/map/components/Map";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { HeobyTable } from "../dashboard/_components/HeobyTable";
import { HeobyDetail } from "./_components/HeobyDetail";

const options = [
  { name: "일번 마을", value: "1" },
  { name: "이번 마을", value: "2" },
  { name: "삼번 마을", value: "3" },
];

export function MapPage() {
  return (
    <BaseLayout>
      {/* 콘텐츠 */}
      <div className="flex flex-col gap-4 my-4">
        {/* 지도 섹션 */}
        <div className="w-full">
          <div className="rounded-3xl bg-amber-50 shadow-md aspect-video md:aspect-[16/9] relative w-full min-h-[400px] md:min-h-[600px]">
            <Map className="rounded-3xl" />
            {/* 마을 선택 드롭다운 */}
            <select className="p-2 absolute right-4 top-4 rounded-md shadow-md bg-white border border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500">
              {options.map((option, index) => (
                <option
                  className="py-2 bg-white"
                  key={index}
                  value={option.value}
                >
                  {option.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* 하단 섹션 */}
        <div className="flex flex-col md:flex-row gap-4">
          {/* 허수아비 목록 */}
          <div className="flex-1">
            <HeobyTable />
          </div>

          {/* 지도 정보 */}
          <div className="flex-1">
            <HeobyDetail />
          </div>
        </div>
      </div>
    </BaseLayout>
  );
}
