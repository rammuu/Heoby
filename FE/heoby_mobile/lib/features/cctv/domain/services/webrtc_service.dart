import 'package:flutter_webrtc/flutter_webrtc.dart';

import '../../data/datasources/webrtc_client.dart';
import '../../data/models/webrtc_models.dart';

/// WebRTC 서비스
class WebRTCService {
  WebRTCClient? _client;
  final String signalingServerUrl;

  WebRTCService({required this.signalingServerUrl});

  /// WebRTC 초기화
  Future<void> initialize() async {
    if (_client != null) {
      return;
    }

    _client = WebRTCClient(
      WebRTCConfig(
        signalingServerUrl: signalingServerUrl,
        autoReconnect: true,
        maxReconnectAttempts: 5,
      ),
    );

    await _client!.connect();
  }

  /// CCTV 연결
  Future<void> connectToCctv(String cctvId) async {
    if (_client == null) {
      throw Exception('WebRTC not initialized');
    }

    // 기존 연결 모두 끊기
    _client!.removeAllPeers();

    // 새 CCTV 연결
    await _client!.sendOffer('cctv-$cctvId');
  }

  /// CCTV 연결 해제
  void disconnectCctv() {
    if (_client == null) return;
    _client!.removeAllPeers();
  }

  /// 원격 스트림 가져오기
  Stream<MediaStream>? getRemoteStream(String cctvId) {
    if (_client == null) return null;
    return _client!.getRemoteStream('cctv-$cctvId');
  }

  /// 이벤트 리스너 등록
  void onTrack(void Function(dynamic data) handler) {
    _client?.on('track', handler);
  }

  /// 종료
  Future<void> dispose() async {
    await _client?.close();
    _client = null;
  }

  /// 클라이언트 상태
  RTCStatus? getStatus() {
    return _client?.getStatus();
  }
}
