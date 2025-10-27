import Map from "../../features/map/components/Map";
import { NotificationSummary } from "../../features/notification/components/NotificationSummary";
import { WeatherTable } from "../../features/weather/components/WeatherTable";
import { BaseBox } from "../../shared/components/Box/BaseBox";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { HeobyTable } from "./_components/HeobyTable";

const options = [
  { name: "일번 마을", value: "1" },
  { name: "이번 마을", value: "2" },
  { name: "삼번 마을", value: "3" },
];

export const DashboardPage = () => {
  return (
    <BaseLayout>
      {/* 콘텐츠 */}
      <div className="flex flex-col md:flex-row gap-4 my-4 ">
        <div className="flex-1 flex flex-col gap-4">
          {/* 박스 부분 */}
          <div className="grid grid-cols-2 gap-4">
            {/* 박스 1 */}
            <BaseBox title="작업 중">
              <p className="text-[#000000] m-3 px-3">5 명</p>
            </BaseBox>

            {/* 박스 2 */}
            <BaseBox title="알림">
              <NotificationSummary />
            </BaseBox>
          </div>

          {/* 테이블 부분 */}
          <HeobyTable />
        </div>
        <div className="flex-1 flex flex-col gap-4">
          {/* 지도 부분 */}
          <div className="rounded-4xl bg-amber-50 shadow-md aspect-square relative hidden md:block">
            <Map />
            {/* 드롭박스 */}
            <select className="p-2 absolute right-0 top-0">
              {options.map((option, index) => (
                <option
                  className="py-2 bg-[#ffffff]"
                  key={index}
                  value={option.value}
                >
                  {option.name}
                </option>
              ))}
            </select>
          </div>

          <WeatherTable />
        </div>
      </div>
    </BaseLayout>
  );
};
