import Map from "../features/map/components/Map";
import { NotificationSummary } from "../features/notification/components/NotificationSummary";
import { Layout } from "../shared/components/Layout/Layout";

export const DashboardPage = () => {
  return (
    <Layout title="대시보드">
      {/* 콘텐츠 */}
      <div className="grid lg:grid-cols-2 gap-8 m-8 md:grid-cols-1">
        {/* 박스 부분 */}
        <div className="grid grid-cols-1 gap-8">
          <div className="grid grid-cols-2 gap-8">
            {/* 박스 1 */}
            {/* <Box /> */}
            <div className="rounded-4xl bg-white shadow-md py-4 aspect-square">
              <div className="text-xl font-semibold  bg-[#F7F4ED]">
                <h3 className="p-3 m-3">작업 중</h3>
              </div>
              <p className="text-[#000000] m-3 px-3">5 명</p>
            </div>

            {/* 박스 2 */}
            {/* <Box /> */}
            <div className="rounded-4xl bg-white shadow-md py-4 aspect-square">
              <div className="text-xl font-semibold  bg-[#F7F4ED]">
                <h3 className="p-3 m-3">알림</h3>
              </div>
              <div className="m-3 px-3">
                <NotificationSummary />
              </div>
            </div>
          </div>
          <div className="rounded-4xl bg-white shadow-md py-4 aspect-2/1">
            <div className="text-xl font-semibold  bg-[#F7F4ED]">
              <h3 className="p-3 m-3">날씨 예보</h3>
            </div>
            <div className="text-[#000000] m-3 px-3">
              <table></table>
            </div>
          </div>
        </div>

        {/* 지도 부분 */}
        <div className="rounded-4xl bg-amber-50 shadow-md aspect-square">
          <Map />
        </div>
      </div>
    </Layout>
  );
};
