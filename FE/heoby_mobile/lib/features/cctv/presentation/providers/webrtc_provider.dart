import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_webrtc/flutter_webrtc.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import '../../data/models/webrtc_models.dart';
import '../../domain/services/webrtc_service.dart';

part 'webrtc_provider.g.dart';

/// WebRTC 서비스 Provider
@riverpod
WebRTCService webrtcService(Ref ref) {
  // TODO: .env에서 URL 가져오기
  const signalingUrl = 'https://k13e106.p.ssafy.io/whep?path=cctv';
  final service = WebRTCService(signalingServerUrl: signalingUrl);

  ref.onDispose(() {
    service.dispose();
  });

  return service;
}

/// WebRTC 연결 상태
@riverpod
class WebrtcConnection extends _$WebrtcConnection {
  @override
  RTCStatus build() {
    return RTCStatus.disconnected;
  }

  /// WebRTC 초기화
  Future<void> initialize() async {
    state = RTCStatus.connecting;
    try {
      final service = ref.read(webrtcServiceProvider);
      await service.initialize();
      state = RTCStatus.connected;
    } catch (e) {
      state = RTCStatus.failed;
      rethrow;
    }
  }

  /// CCTV 연결
  Future<void> connectToCctv(String cctvId) async {
    try {
      final service = ref.read(webrtcServiceProvider);
      await service.connectToCctv(cctvId);
    } catch (e) {
      rethrow;
    }
  }

  /// CCTV 연결 해제
  void disconnectCctv() {
    final service = ref.read(webrtcServiceProvider);
    service.disconnectCctv();
  }
}

/// 현재 연결된 CCTV ID
@riverpod
class ConnectedCctv extends _$ConnectedCctv {
  @override
  String? build() {
    return null;
  }

  void setCctv(String? cctvId) {
    state = cctvId;
  }
}

/// CCTV 스트림 Provider
@riverpod
Stream<MediaStream> cctvStream(Ref ref, String cctvId) {
  final service = ref.watch(webrtcServiceProvider);
  return service.getRemoteStream(cctvId) ?? Stream<MediaStream>.empty();
}
