import { useCctvStream } from "@/features/cctv";
import { Camera, Settings, Video, VideoOff } from "lucide-react";
import { useEffect, useState } from "react";
import { BaseBox } from "../../shared/components/Box/BaseBox";
import { StatsBar } from "../../shared/components/Box/StatsBar";
import { BaseLayout } from "../../shared/components/Layout/BaseLayout";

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
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 4,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 5,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 6,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 7,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 8,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 9,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 21,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 22,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 23,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 24,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
  {
    id: 25,
    name: "중앙 CCTV",
    location: "일번 마을 중앙",
    status: "온라인",
    lastUpdate: "방금 전",
  },
];

export function CctvPage() {
  const [selectedCctv, setSelectedCctv] = useState(cctvList[0]);
  const [isPlaying] = useState(true);

  // WebRTC 훅 사용
  const { videoRef, connectionStatus, isConnected, isInitialized, switchCctv } =
    useCctvStream();

  // CCTV 선택 변경 시 스트림 전환
  useEffect(() => {
    if (!isInitialized) {
      return;
    }

    switchCctv(selectedCctv.id);
  }, [isInitialized, selectedCctv.id, switchCctv]);

  const statsItems = [
    {
      icon: Camera,
      label: "전체",
      value: cctvList.length,
      color: "gray" as const,
    },
    {
      icon: Video,
      label: "온라인",
      value: cctvList.filter((c) => c.status === "온라인").length,
      color: "green" as const,
    },
    {
      icon: VideoOff,
      label: "오프라인",
      value: cctvList.filter((c) => c.status === "오프라인").length,
      color: "red" as const,
    },
    { icon: Settings, label: "점검 중", value: 0, color: "yellow" as const },
  ];

  return (
    <BaseLayout>
      <div className="flex flex-col gap-4 my-4">
        {/* 통계 섹션 */}
        <StatsBar items={statsItems} />

        <div className="flex flex-col lg:flex-row gap-4">
          <div className="lg:flex-1 min-w-0">
            <BaseBox title={selectedCctv.name}>
              <div className="relative w-full aspect-video bg-gray-900 rounded-lg overflow-hidden">
                {/* 비디오 스트림 */}
                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted={!isPlaying}
                  className="w-full h-full object-cover"
                />

                {/* 스트림 없을 때 플레이스홀더 */}
                {!isConnected && (
                  <div className="absolute inset-0 flex items-center justify-center bg-gray-900">
                    <div className="text-center text-gray-400">
                      <Camera className="w-16 h-16 mx-auto mb-4" />
                      <p className="text-lg">
                        {connectionStatus === "connecting"
                          ? "연결 중..."
                          : "CCTV 피드"}
                      </p>
                      <p className="text-sm mt-2">{selectedCctv.location}</p>
                      <p className="text-xs mt-1">
                        {connectionStatus === "failed" && "연결 실패"}
                        {connectionStatus === "disconnected" && "연결 대기 중"}
                        {connectionStatus === "connecting" && "연결 시도 중..."}
                      </p>
                    </div>
                  </div>
                )}

                <div className="absolute top-4 left-4">
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-semibold ${
                      isConnected
                        ? "bg-green-500 text-white"
                        : connectionStatus === "connecting"
                        ? "bg-yellow-500 text-white"
                        : "bg-red-500 text-white"
                    }`}
                  >
                    {isConnected
                      ? "연결됨"
                      : connectionStatus === "connecting"
                      ? "연결 중"
                      : "연결 안됨"}
                  </span>
                </div>
              </div>
            </BaseBox>
          </div>
          {/* <div className="flex flex-col min-h-0 min-w-0 flex-[80px] md:flex-none md:w-[200px]"> */}
          <div className="lg:w-[300px] min-w-0 flex flex-col min-h-0">
            <BaseBox
              title="CCTV 목록"
              contentClassName="flex-1 flex-col items-stretch overflow-hidden"
            >
              {/* <div className="p-4 space-y-2 overflow-y-auto flex-1"> */}
              <div className="flex-1 overflow-y-auto space-y-3 p-4  md:max-h-[20rem]">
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
          </div>
        </div>
      </div>
    </BaseLayout>
  );
}
