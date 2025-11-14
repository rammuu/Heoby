import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:heoby_mobile/core/constants/app_constants.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:intl/intl.dart';

class NotificationListItem extends StatelessWidget {
  const NotificationListItem({super.key, required this.alert});

  final NotificationAlertEntity alert;

  Color _getLevelColor() {
    final level = alert.level.toLowerCase();
    if (level == 'critical' || level == 'emergency') {
      return Colors.red;
    } else if (level == 'warning') {
      return Colors.orange;
    }
    return Colors.green;
  }

  Color _getLevelBackgroundColor() {
    final level = alert.level.toLowerCase();
    if (level == 'critical' || level == 'emergency') {
      return Colors.red.shade100;
    } else if (level == 'warning') {
      return Colors.orange.shade100;
    }
    return Colors.green.shade100;
  }

  String _getLevelText() {
    final level = alert.level.toLowerCase();
    if (level == 'critical' || level == 'emergency') {
      return '긴급';
    } else if (level == 'warning') {
      return '경고';
    }
    return '정보';
  }

  String _getTypeIcon() {
    final type = alert.type.toLowerCase();
    if (type.contains('boar') || type.contains('멧돼지')) {
      return '🐗';
    } else if (type.contains('animal') || type.contains('동물')) {
      return '🐾';
    } else if (type.contains('person') || type.contains('사람')) {
      return '👤';
    } else if (type.contains('weather') || type.contains('날씨')) {
      return '🌤️';
    }
    return '🔔';
  }

  @override
  Widget build(BuildContext context) {
    final dateFormat = DateFormat('yyyy-MM-dd HH:mm');
    DateTime? parsedDate;

    try {
      parsedDate = DateTime.parse(alert.occurredAt);
    } catch (e) {
      parsedDate = DateTime.now();
    }

    return InkWell(
      onTap: () {
        context.push(AppConstants.notificationDetailPath.path, extra: alert);
      },
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: !alert.isRead ? Colors.blue.shade50.withValues(alpha: 0.3) : Colors.transparent,
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // 읽음/안읽음 아이콘
            Padding(
              padding: const EdgeInsets.only(top: 4),
              child: Icon(
                alert.isRead ? Icons.mail_outline : Icons.mail,
                size: 20,
                color: alert.isRead ? Colors.grey.shade800 : Colors.blue.shade600,
              ),
            ),
            const SizedBox(width: 12),
            // 알림 내용
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // 타입 아이콘 + 레벨 배지
                  Row(
                    children: [
                      Text(_getTypeIcon(), style: const TextStyle(fontSize: 18)),
                      const SizedBox(width: 8),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                        decoration: BoxDecoration(
                          color: _getLevelBackgroundColor(),
                          border: Border.all(color: _getLevelColor().withValues(alpha: 0.3)),
                          borderRadius: BorderRadius.circular(12),
                        ),
                        child: Text(
                          _getLevelText(),
                          style: TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w600,
                            color: _getLevelColor().withValues(alpha: 0.9),
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      // 허수아비 이름
                      Expanded(
                        child: Text(
                          alert.heobyName,
                          style: const TextStyle(
                            fontSize: 12,
                            color: Colors.black87,
                            fontWeight: FontWeight.w600,
                          ),
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  // 메시지
                  Text(
                    alert.message,
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: !alert.isRead ? FontWeight.w600 : FontWeight.w500,
                      color: Colors.black87,
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 8),
                  // 날짜/시간
                  Row(
                    children: [
                      const Icon(Icons.access_time, size: 12, color: Colors.black54),
                      const SizedBox(width: 4),
                      Text(
                        dateFormat.format(parsedDate),
                        style: const TextStyle(fontSize: 12, color: Colors.black54),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
