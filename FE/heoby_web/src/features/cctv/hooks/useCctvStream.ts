/**
 * CCTV 스트림 관리 훅 (React Query)
 */

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef } from "react";
import {
  connectToCctv,
  disconnectCctv,
  getCctvWebRTCClient,
  initializeCctvWebRTC,
} from "../api/webrtc";
import { useCctvStore } from "../store/cctvStore";
import type { ConnectionStatus } from "../type/domain/cctv.domain";
import { CONNECTION_STATUS } from "../type/domain/cctv.domain";

// Query Keys
export const CCTV_KEYS = {
  type: ["cctv"] as const,
  connection: () => [...CCTV_KEYS.type, "connection"] as const,
  stream: (cctvId?: number) =>
    cctvId
      ? ([...CCTV_KEYS.type, "stream", cctvId] as const)
      : ([...CCTV_KEYS.type, "stream"] as const),
};

interface WebRTCConnection {
  status: ConnectionStatus;
  stream: MediaStream | null;
}

/**
 * WebRTC 연결 초기화 Query
 */
export function useWebRTCConnection() {
  const setConnectionStatus = useCctvStore(
    (state) => state.setConnectionStatus
  );
  const setStream = useCctvStore((state) => state.setStream);
  const videoRef = useRef<HTMLVideoElement>(null);

  const query = useQuery<WebRTCConnection, Error>({
    queryKey: CCTV_KEYS.connection(),
    queryFn: async () => {
      // 이미 초기화된 클라이언트가 있는지 확인
      let webrtc = getCctvWebRTCClient();

      // 없으면 새로 초기화
      if (!webrtc) {
        console.log("[useCctvStream] Initializing new WebRTC client");
        webrtc = initializeCctvWebRTC();

        // 연결 시도
        await webrtc.connect();
      } else {
        console.log("[useCctvStream] Using existing WebRTC client");
      }

      return {
        status: CONNECTION_STATUS.DISCONNECTED,
        stream: null,
      };
    },
    staleTime: Infinity, // 한 번만 실행
    gcTime: Infinity, // 캐시를 계속 유지
    refetchOnMount: false, // 마운트 시 재실행하지 않음
    refetchOnWindowFocus: false, // 윈도우 포커스 시 재실행하지 않음
    retry: 1,
  });

  // WebRTC 이벤트 리스너 설정
  useEffect(() => {
    const webrtc = getCctvWebRTCClient();
    if (!webrtc) return;

    // Peer 연결 이벤트
    const unsubscribeConnected = webrtc.on("peer-connected", (data) => {
      const { peerId } = data as { peerId: string };
      console.log("Peer connected:", peerId);
      setConnectionStatus(CONNECTION_STATUS.CONNECTED);
    });

    // Peer 연결 해제 이벤트
    const unsubscribeDisconnected = webrtc.on("peer-disconnected", (data) => {
      const { peerId } = data as { peerId: string };
      console.log("Peer disconnected:", peerId);
      setConnectionStatus(CONNECTION_STATUS.DISCONNECTED);
      setStream(null);
      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }
    });

    // 원격 스트림 수신 이벤트
    const unsubscribeTrack = webrtc.on("track", (data) => {
      const { stream } = data as { stream: MediaStream };
      console.log("Received remote stream:", stream);
      setStream(stream);

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    });

    // Cleanup
    return () => {
      unsubscribeConnected();
      unsubscribeDisconnected();
      unsubscribeTrack();
    };
  }, [setConnectionStatus, setStream]);

  // 컴포넌트 언마운트 시 정리
  // 주의: React Strict Mode에서는 두 번 마운트/언마운트되므로
  // 전역 WebRTC 인스턴스를 바로 종료하지 않음
  // 대신 애플리케이션 종료 시에만 정리되도록 함
  useEffect(() => {
    return () => {
      // cleanup 시 WebRTC 종료하지 않음
      // 필요시 수동으로 disconnect() 호출
      console.log("[useCctvStream] Component unmounting, but keeping WebRTC connection");
    };
  }, []);

  return { query, videoRef };
}

/**
 * CCTV 전환 Mutation
 */
export function useSwitchCctv() {
  const queryClient = useQueryClient();
  const setConnectionStatus = useCctvStore(
    (state) => state.setConnectionStatus
  );
  const clearStream = useCctvStore((state) => state.clearStream);

  return useMutation<void, Error, number>({
    mutationKey: CCTV_KEYS.stream(),
    mutationFn: async (cctvId: number) => {
      setConnectionStatus(CONNECTION_STATUS.CONNECTING);

      // 기존 스트림 정리
      clearStream();

      // 새 CCTV 연결
      await connectToCctv(cctvId);
    },
    onError: (error) => {
      console.error("Failed to switch CCTV:", error);
      setConnectionStatus(CONNECTION_STATUS.FAILED);
    },
    onSuccess: () => {
      // 스트림 쿼리 무효화
      queryClient.invalidateQueries({ queryKey: CCTV_KEYS.stream() });
    },
  });
}

/**
 * CCTV 연결 해제 Mutation
 */
export function useDisconnectCctv() {
  const setConnectionStatus = useCctvStore(
    (state) => state.setConnectionStatus
  );
  const clearStream = useCctvStore((state) => state.clearStream);

  return useMutation<void, Error, void>({
    mutationKey: [...CCTV_KEYS.type, "disconnect"],
    mutationFn: async () => {
      clearStream();
      disconnectCctv();
    },
    onSuccess: () => {
      setConnectionStatus(CONNECTION_STATUS.DISCONNECTED);
    },
  });
}

/**
 * 통합 CCTV 스트림 훅
 */
export function useCctvStream() {
  const { query, videoRef } = useWebRTCConnection();
  const switchMutation = useSwitchCctv();
  const disconnectMutation = useDisconnectCctv();

  const connectionStatus = useCctvStore((state) => state.connectionStatus);
  const stream = useCctvStore((state) => state.stream);

  return {
    videoRef,
    connectionStatus,
    isConnected: connectionStatus === CONNECTION_STATUS.CONNECTED,
    stream,
    isInitialized: query.isSuccess,
    isLoading: query.isLoading || switchMutation.isPending,
    isError: query.isError || switchMutation.isError,
    error: query.error || switchMutation.error,
    switchCctv: switchMutation.mutateAsync,
    disconnect: disconnectMutation.mutate,
  };
}
