import 'package:flutter/material.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';
import 'package:intl/intl.dart';

class NotificationDetail extends StatelessWidget {
  const NotificationDetail({
    super.key,
    required this.alert,
    this.onMarkAsRead,
    this.onDelete,
  });

  final NotificationAlertEntity alert;
  final Function(String)? onMarkAsRead;
  final Function(String)? onDelete;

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

  String _getTypeIcon() {
    final type = alert.type.toLowerCase();
    if (type.contains('animal') || type.contains('동물')) {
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

    return BaseBox(
      title: '알림 상세',
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // 헤더
            Row(
              children: [
                Text(_getTypeIcon(), style: const TextStyle(fontSize: 32)),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                        decoration: BoxDecoration(
                          color: _getLevelBackgroundColor(),
                          border: Border.all(color: _getLevelColor().withOpacity(0.3)),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          alert.level,
                          style: TextStyle(
                            fontSize: 14,
                            fontWeight: FontWeight.w700,
                            color: _getLevelColor().withOpacity(0.9),
                          ),
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        alert.type,
                        style: TextStyle(fontSize: 14, color: Colors.grey.shade600),
                      ),
                    ],
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            // 허수아비 이름
            Row(
              children: [
                Icon(Icons.location_on, size: 16, color: Colors.grey.shade500),
                const SizedBox(width: 8),
                Text(
                  alert.heobyName,
                  style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: Colors.black87),
                ),
              ],
            ),
            const SizedBox(height: 8),
            // 날짜/시간
            Row(
              children: [
                Icon(Icons.access_time, size: 16, color: Colors.grey.shade500),
                const SizedBox(width: 8),
                Text(
                  dateFormat.format(parsedDate),
                  style: TextStyle(fontSize: 14, color: Colors.grey.shade500),
                ),
              ],
            ),
            const SizedBox(height: 20),
            // 구분선
            Divider(color: Colors.grey.shade200),
            const SizedBox(height: 20),
            // 메시지 내용
            const Text(
              '알림 내용',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700, color: Colors.black87),
            ),
            const SizedBox(height: 12),
            Text(
              alert.message,
              style: TextStyle(fontSize: 14, color: Colors.grey.shade700, height: 1.5),
            ),
            // 스냅샷 이미지 (있으면)
            if (alert.snapshotUrl.isNotEmpty) ...[
              const SizedBox(height: 20),
              const Text(
                '캡처 이미지',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700, color: Colors.black87),
              ),
              const SizedBox(height: 12),
              ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: Image.network(
                  alert.snapshotUrl,
                  width: double.infinity,
                  fit: BoxFit.cover,
                  errorBuilder: (context, error, stackTrace) {
                    return Container(
                      height: 200,
                      decoration: BoxDecoration(
                        color: Colors.grey.shade200,
                        borderRadius: BorderRadius.circular(8),
                      ),
                      child: const Center(
                        child: Icon(Icons.broken_image, size: 48, color: Colors.grey),
                      ),
                    );
                  },
                ),
              ),
            ],
            const SizedBox(height: 24),
            // 액션 버튼
            if (onMarkAsRead != null || onDelete != null) ...[
              Divider(color: Colors.grey.shade200),
              const SizedBox(height: 16),
              Row(
                children: [
                  if (!alert.isRead && onMarkAsRead != null)
                    Expanded(
                      child: ElevatedButton(
                        onPressed: () => onMarkAsRead!(alert.alertUuid),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: Colors.blue.shade500,
                          foregroundColor: Colors.white,
                          padding: const EdgeInsets.symmetric(vertical: 12),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                        ),
                        child: const Text('읽음 처리', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
                      ),
                    ),
                  if (!alert.isRead && onMarkAsRead != null && onDelete != null) const SizedBox(width: 8),
                  if (onDelete != null)
                    Expanded(
                      child: OutlinedButton(
                        onPressed: () => onDelete!(alert.alertUuid),
                        style: OutlinedButton.styleFrom(
                          foregroundColor: Colors.red.shade600,
                          side: BorderSide(color: Colors.red.shade300),
                          padding: const EdgeInsets.symmetric(vertical: 12),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                        ),
                        child: const Text('삭제', style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
                      ),
                    ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}
