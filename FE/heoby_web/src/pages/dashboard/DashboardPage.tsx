import { useAutoSelectHeoby } from "../../features/heoby/hooks/useAutoSelectHeoby";
import { WeatherTable } from "../../features/weather/components/WeatherTable";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { HeobyTable } from "./_components/HeobyTable";
import { MapTable } from "./_components/MapTable";
import { NotificationSummary } from "./_components/NotificationSummary";
import { WorkingSummary } from "./_components/WorkingSummary";

export const DashboardPage = () => {
  // 첫 번째 허수아비 자동 선택
  useAutoSelectHeoby();

  return (
    <BaseLayout>
      <div className="flex flex-col md:flex-row gap-4 my-4 ">
        <div className="flex-1 flex gap-4 flex-col md:flex-row">
          <div className="flex-1">
            <WorkingSummary />
          </div>
          <div className="flex-2">
            <NotificationSummary />
          </div>
        </div>
        <div className="flex-1">
          <WeatherTable />
        </div>
      </div>

      <div className="flex flex-col md:flex-row gap-4 my-4 ">
        <div className="flex-1 aspect-square">
          <HeobyTable />
        </div>
        <div className="flex-1">
          <MapTable />
        </div>
      </div>
    </BaseLayout>
  );
};
