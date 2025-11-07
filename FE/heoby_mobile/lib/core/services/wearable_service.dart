import 'package:flutter/services.dart';
import 'package:logger/logger.dart';

class WearableService {
  static const platform = MethodChannel('com.sunshinemoongit.heoby_mobile/wearable');
  static final _logger = Logger();

  /// 워치로 알림 전송
  static Future<void> sendNotificationToWatch({
    required String title,
    required String body,
    String? notificationId,
  }) async {
    try {
      await platform.invokeMethod('sendNotificationToWatch', {
        'title': title,
        'body': body,
        'notificationId': notificationId ?? DateTime.now().millisecondsSinceEpoch.toString(),
      });
      _logger.i('Notification sent to watch: $title');
    } on PlatformException catch (e) {
      _logger.e('Failed to send notification to watch: ${e.message}');
    }
  }
}
