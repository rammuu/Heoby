import { useState } from "react";
import { useCctvStream } from "@/features/cctv";
import { BaseLayout } from "@/shared/components/Layout/BaseLayout";
import { BaseBox } from "@/shared/components/Box/BaseBox";
import { CCTVPlayer } from "./components/CCTVPlayer";

export function CctvTestPage() {
  const [path, setPath] = useState("cctv");
  const {
    videoRef,
    connectionStatus,
    isConnected,
    isLoading,
    error,
    switchCctv,
    disconnect,
  } = useCctvStream();

  const handleConnect = async () => {
    try {
      await switchCctv(path);
    } catch (err) {
      console.error("테스트 연결 실패:", err);
    }
  };

  const handleDisconnect = () => {
    disconnect();
  };

  return (
    <BaseLayout>
      <div className="py-6 flex flex-col gap-6">
        <BaseBox title="WHEP 테스트" contentPadding={24}>
          <div className="flex flex-col gap-4">
            <label className="flex flex-col gap-2 text-sm">
              <span className="font-semibold text-gray-700">
                path (예: cctv 또는 cctv-123)
              </span>
              <input
                className="rounded-md border border-gray-300 px-3 py-2 text-sm"
                value={path}
                onChange={(event) => setPath(event.target.value)}
              />
            </label>

            <div className="flex gap-3">
              <button
                type="button"
                onClick={handleConnect}
                className="rounded-md bg-blue-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
                disabled={isLoading}
              >
                {isLoading ? "연결 중..." : "연결"}
              </button>
              <button
                type="button"
                onClick={handleDisconnect}
                className="rounded-md border border-gray-300 px-4 py-2 text-sm font-semibold text-gray-700"
              >
                연결 해제
              </button>
            </div>

            <div className="text-sm text-gray-600">
              <p>상태: {connectionStatus}</p>
              {error && <p className="text-red-500">에러: {error.message}</p>}
            </div>
          </div>
        </BaseBox>

        <BaseBox title="스트림 미리보기" contentPadding={0}>
          <div className="relative w-full aspect-video bg-black rounded-xl overflow-hidden">
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="w-full h-full object-contain bg-black"
            />

            {!isConnected && (
              <div className="absolute inset-0 flex items-center justify-center text-white text-sm bg-black/60">
                {isLoading ? "연결 중..." : "대기 중"}
              </div>
            )}
          </div>
        </BaseBox>

        <BaseBox title="직접 연결 테스트 (고정 URL)" contentPadding={0}>
          <div className="relative w-full aspect-video bg-black rounded-xl overflow-hidden">
            <CCTVPlayer />
          </div>
        </BaseBox>
      </div>
    </BaseLayout>
  );
}
