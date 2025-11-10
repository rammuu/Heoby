import 'package:flutter/material.dart';
import 'package:heoby_mobile/core/theme/theme.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:intl/intl.dart';

class NotificationDetail extends StatelessWidget {
  const NotificationDetail({super.key, required this.alert});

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

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // 헤더
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(_getTypeIcon(), style: const TextStyle(fontSize: 40)),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                    decoration: BoxDecoration(
                      color: _getLevelBackgroundColor(),
                      border: Border.all(color: _getLevelColor().withOpacity(0.3)),
                      borderRadius: AppSpacing.borderRadiusFull,
                    ),
                    child: Text(
                      alert.level.toUpperCase(),
                      style: AppTypography.labelMedium.copyWith(
                        fontWeight: AppTypography.fontWeightExtraBold,
                        color: _getLevelColor().withOpacity(0.9),
                        letterSpacing: AppTypography.letterSpacingWide,
                      ),
                    ),
                  ),
                  AppSpacing.gapVerticalSm,
                  Text(
                    alert.type,
                    style: AppTypography.titleMedium.copyWith(color: AppColors.textSecondary),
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
            Icon(Icons.location_on, size: AppSpacing.iconSm, color: AppColors.textMuted),
            AppSpacing.gapHorizontalSm,
            Text(
              alert.heobyName,
              style: AppTypography.titleMedium.copyWith(
                fontWeight: AppTypography.fontWeightSemiBold,
              ),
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
        Text(
          '알림 내용',
          style: AppTypography.headlineMedium,
        ),
        AppSpacing.gapVerticalSm,
        Text(
          alert.message,
          style: AppTypography.bodyLarge.copyWith(
            height: AppTypography.lineHeightRelaxed,
            color: AppColors.textPrimary,
          ),
        ),
        // 스냅샷 이미지 (있으면)
        if (alert.snapshotUrl.isNotEmpty) ...[
          const SizedBox(height: 20),
          Text(
            '캡처 이미지',
            style: AppTypography.headlineMedium,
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
      ],
    );
  }
}
