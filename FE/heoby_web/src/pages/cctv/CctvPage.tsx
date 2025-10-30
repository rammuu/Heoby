import { useState } from "react";
import { BaseBox } from "../../shared/components/Box/BaseBox";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";
import { StatsBar } from "../../shared/components/Box/StatsBar";
import { Camera, Play, Pause, Maximize2, Video, VideoOff, Settings } from "lucide-react";

const cctvList = [
  {
    id: 1,
    name: "입구 CCTV",
    location: "일번 마을 입구",
    status: "온라인",
    lastUpdate: "1분 전",
  },
  {
    id: 2,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 3,
    name: "출구 CCTV",
    location: "일번 마을 출구",
    status: "오프라인",
    lastUpdate: "10분 전",
  },
  {
    id: 4,
    name: "북쪽 CCTV",
    location: "이번 마을 북쪽",
    status: "온라인",
    lastUpdate: "2분 전",
  },
];

export function CctvPage() {
  const [selectedCctv, setSelectedCctv] = useState(cctvList[0]);
  const [isPlaying, setIsPlaying] = useState(true);

  const statsItems = [
    { icon: Camera, label: "전체", value: cctvList.length, color: "gray" as const },
    { icon: Video, label: "온라인", value: cctvList.filter((c) => c.status === "온라인").length, color: "green" as const },
    { icon: VideoOff, label: "오프라인", value: cctvList.filter((c) => c.status === "오프라인").length, color: "red" as const },
    { icon: Settings, label: "점검 중", value: 0, color: "yellow" as const },
  ];

  return (
    <BaseLayout>
      <div className="flex flex-col gap-4 my-4">
        {/* 통계 섹션 */}
        <StatsBar items={statsItems} />

        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1">
            <BaseBox title={selectedCctv.name}>
              <div className="relative aspect-video bg-gray-900 rounded-lg overflow-hidden">
                <div className="absolute inset-0 flex items-center justify-center">
                  <div className="text-center text-gray-400">
                    <Camera className="w-16 h-16 mx-auto mb-4" />
                    <p className="text-lg">CCTV 피드</p>
                    <p className="text-sm mt-2">{selectedCctv.location}</p>
                    <p className="text-xs mt-1">
                      마지막 업데이트: {selectedCctv.lastUpdate}
                    </p>
                  </div>
                </div>

                <div className="absolute top-4 left-4">
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-semibold ${
                      selectedCctv.status === "온라인"
                        ? "bg-green-500 text-white"
                        : "bg-red-500 text-white"
                    }`}
                  >
                    {selectedCctv.status}
                  </span>
                </div>

                <div className="absolute bottom-4 left-1/2 -translate-x-1/2 flex gap-2">
                  <button
                    onClick={() => setIsPlaying(!isPlaying)}
                    className="p-3 bg-white/90 hover:bg-white rounded-full transition"
                  >
                    {isPlaying ? (
                      <Pause className="w-5 h-5 text-gray-800" />
                    ) : (
                      <Play className="w-5 h-5 text-gray-800" />
                    )}
                  </button>
                  <button className="p-3 bg-white/90 hover:bg-white rounded-full transition">
                    <Maximize2 className="w-5 h-5 text-gray-800" />
                  </button>
                </div>
              </div>

              <div className="p-4 border-t">
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-gray-600">위치:</span>
                    <span className="ml-2 font-medium">
                      {selectedCctv.location}
                    </span>
                  </div>
                  <div>
                    <span className="text-gray-600">상태:</span>
                    <span
                      className={`ml-2 font-medium ${
                        selectedCctv.status === "온라인"
                          ? "text-green-600"
                          : "text-red-600"
                      }`}
                    >
                      {selectedCctv.status}
                    </span>
                  </div>
                </div>
              </div>
            </BaseBox>
          </div>

          <div className="md:w-80 flex flex-col gap-4">
            <BaseBox title="CCTV 목록">
              <div className="p-4 space-y-2">
                {cctvList.map((cctv) => (
                  <button
                    key={cctv.id}
                    onClick={() => setSelectedCctv(cctv)}
                    className={`w-full p-3 text-left border rounded-lg transition ${
                      selectedCctv.id === cctv.id
                        ? "border-blue-500 bg-blue-50"
                        : "border-gray-300 hover:bg-gray-50"
                    }`}
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="font-medium text-sm">{cctv.name}</div>
                        <div className="text-xs text-gray-600 mt-1">
                          {cctv.location}
                        </div>
                      </div>
                      <span
                        className={`text-xs px-2 py-1 rounded-full ${
                          cctv.status === "온라인"
                            ? "bg-green-100 text-green-700"
                            : "bg-red-100 text-red-700"
                        }`}
                      >
                        {cctv.status}
                      </span>
                    </div>
                    <div className="text-xs text-gray-500 mt-2">
                      {cctv.lastUpdate}
                    </div>
                  </button>
                ))}
              </div>
            </BaseBox>

            <BaseBox title="빠른 기능">
              <div className="p-4 space-y-2">
                <button className="w-full px-4 py-2 text-sm bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition">
                  전체 화면 보기
                </button>
                <button className="w-full px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50 transition">
                  녹화 시작
                </button>
                <button className="w-full px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50 transition">
                  스냅샷 저장
                </button>
                <button className="w-full px-4 py-2 text-sm border border-gray-300 rounded-lg hover:bg-gray-50 transition">
                  설정
                </button>
              </div>
            </BaseBox>
          </div>
        </div>
      </div>
    </BaseLayout>
  );
}
