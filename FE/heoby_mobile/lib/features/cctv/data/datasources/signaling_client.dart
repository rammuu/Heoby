import 'dart:async';
import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';
import '../../../../core/utils/logger.dart';
import '../models/webrtc_models.dart';

typedef SignalingEventHandler = void Function(Map<String, dynamic> message);

/// WebSocket 기반 시그널링 클라이언트
class SignalingClient {
  final String url;
  final int maxReconnectAttempts;
  final String? Function()? getToken;

  WebSocketChannel? _channel;
  SignalingStatus _status = SignalingStatus.disconnected;
  int _reconnectAttempts = 0;
  Timer? _reconnectTimer;

  final Map<SignalingMessageType, Set<SignalingEventHandler>> _eventHandlers = {};

  SignalingClient({
    required this.url,
    this.maxReconnectAttempts = 5,
    this.getToken,
  });

  /// 연결 시작
  void connect() {
    if (_status == SignalingStatus.connected || _status == SignalingStatus.connecting) {
      return;
    }

    try {
      _setStatus(SignalingStatus.connecting);

      // WebSocket URL에 토큰 추가 (필요한 경우)
      String wsUrl = url;
      if (getToken != null) {
        final token = getToken!();
        if (token != null) {
          wsUrl = '$url?token=$token';
        }
      }

      _channel = WebSocketChannel.connect(Uri.parse(wsUrl));

      // 메시지 수신 리스너
      _channel!.stream.listen(
        _handleMessage,
        onError: _handleError,
        onDone: _handleDisconnect,
      );

      _setStatus(SignalingStatus.connected);
      _reconnectAttempts = 0;
      AppLogger.i('Signaling connected to $url');
    } catch (e) {
      AppLogger.e('Failed to connect signaling: $e');
      _handleError(e);
    }
  }

  /// 메시지 전송
  void send(Map<String, dynamic> message) {
    if (_status != SignalingStatus.connected || _channel == null) {
      AppLogger.w('Cannot send message: not connected');
      return;
    }

    try {
      final jsonString = json.encode(message);
      _channel!.sink.add(jsonString);
      AppLogger.d('Sent signaling message: ${message['type']}');
    } catch (e) {
      AppLogger.e('Failed to send message: $e');
    }
  }

  /// 메시지 수신 처리
  void _handleMessage(dynamic data) {
    try {
      final message = json.decode(data as String) as Map<String, dynamic>;
      final typeStr = message['type'] as String?;

      if (typeStr == null) return;

      // 메시지 타입 매핑
      SignalingMessageType? messageType;
      switch (typeStr) {
        case 'offer':
          messageType = SignalingMessageType.offer;
          break;
        case 'answer':
          messageType = SignalingMessageType.answer;
          break;
        case 'ice-candidate':
          messageType = SignalingMessageType.iceCandidate;
          break;
        case 'join':
          messageType = SignalingMessageType.join;
          break;
        case 'leave':
          messageType = SignalingMessageType.leave;
          break;
        case 'error':
          messageType = SignalingMessageType.error;
          break;
      }

      if (messageType != null) {
        _emit(messageType, message);
      }
    } catch (e) {
      AppLogger.e('Failed to handle message: $e');
    }
  }

  /// 에러 처리
  void _handleError(dynamic error) {
    AppLogger.e('Signaling error: $error');
    _tryReconnect();
  }

  /// 연결 해제 처리
  void _handleDisconnect() {
    AppLogger.w('Signaling disconnected');
    _setStatus(SignalingStatus.disconnected);
    _tryReconnect();
  }

  /// 재연결 시도
  void _tryReconnect() {
    if (_reconnectAttempts >= maxReconnectAttempts) {
      AppLogger.e('Max reconnect attempts reached');
      return;
    }

    _reconnectAttempts++;
    final delay = Duration(seconds: _reconnectAttempts * 2);

    AppLogger.i('Reconnecting in ${delay.inSeconds}s... (attempt $_reconnectAttempts/$maxReconnectAttempts)');

    _reconnectTimer?.cancel();
    _reconnectTimer = Timer(delay, () {
      connect();
    });
  }

  /// 이벤트 핸들러 등록
  void on(SignalingMessageType type, SignalingEventHandler handler) {
    _eventHandlers.putIfAbsent(type, () => {});
    _eventHandlers[type]!.add(handler);
  }

  /// 이벤트 핸들러 제거
  void off(SignalingMessageType type, SignalingEventHandler handler) {
    _eventHandlers[type]?.remove(handler);
  }

  /// 이벤트 발생
  void _emit(SignalingMessageType type, Map<String, dynamic> data) {
    final handlers = _eventHandlers[type];
    if (handlers != null) {
      for (final handler in handlers) {
        try {
          handler(data);
        } catch (e) {
          AppLogger.e('Error in signaling event handler: $e');
        }
      }
    }
  }

  /// 상태 변경
  void _setStatus(SignalingStatus status) {
    _status = status;
  }

  /// 현재 상태
  SignalingStatus get status => _status;

  /// 연결 종료
  void close() {
    _reconnectTimer?.cancel();
    _channel?.sink.close();
    _channel = null;
    _eventHandlers.clear();
    _setStatus(SignalingStatus.disconnected);
    AppLogger.i('Signaling client closed');
  }
}
