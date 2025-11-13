import { useCctvStream } from "@/features/cctv";
import { BaseBox } from "@/shared/components/Box/BaseBox";
import { BaseLayout } from "@/shared/components/Layout/BaseLayout";
import { useState } from "react";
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
        <BaseBox title="직접 연결 테스트 (고정 URL)" contentPadding={0}>
          <div className="relative w-full aspect-video bg-black rounded-xl overflow-hidden rounded-t-none">
            <CCTVPlayer />
          </div>
        </BaseBox>
      </div>
    </BaseLayout>
  );
}
