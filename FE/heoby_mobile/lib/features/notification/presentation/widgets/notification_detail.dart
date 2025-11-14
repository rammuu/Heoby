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

  String _getLevelText() {
    final level = alert.level.toLowerCase();
    if (level == 'critical' || level == 'emergency') {
      return '긴급';
    } else if (level == 'warning') {
      return '경고';
    }
    return '정보';
  }

  String _getTypeText() {
    final type = alert.type.toLowerCase();
    if (type.contains('boar') || type.contains('멧돼지')) {
      return '멧돼지 감지';
    } else if (type.contains('animal') || type.contains('동물')) {
      return '동물 감지';
    } else if (type.contains('person') || type.contains('사람')) {
      return '사람 감지';
    } else if (type.contains('weather') || type.contains('날씨')) {
      return '날씨 알림';
    }
    return alert.type;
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
                      border: Border.all(color: _getLevelColor().withValues(alpha: 0.3)),
                      borderRadius: AppSpacing.borderRadiusFull,
                    ),
                    child: Text(
                      _getLevelText(),
                      style: AppTypography.labelMedium.copyWith(
                        fontWeight: AppTypography.fontWeightExtraBold,
                        color: _getLevelColor().withValues(alpha: 0.9),
                        letterSpacing: AppTypography.letterSpacingWide,
                      ),
                    ),
                  ),
                  AppSpacing.gapVerticalSm,
                  Text(
                    _getTypeText(),
                    style: AppTypography.titleMedium.copyWith(
                      color: AppColors.textPrimary,
                      fontWeight: AppTypography.fontWeightSemiBold,
                    ),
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
            Icon(Icons.location_on, size: AppSpacing.iconSm, color: AppColors.textPrimary),
            AppSpacing.gapHorizontalSm,
            Text(
              alert.heobyName,
              style: AppTypography.titleMedium.copyWith(
                fontWeight: AppTypography.fontWeightSemiBold,
                color: AppColors.textPrimary,
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        // 날짜/시간
        Row(
          children: [
            Icon(Icons.access_time, size: 16, color: AppColors.textPrimary),
            const SizedBox(width: 8),
            Text(
              dateFormat.format(parsedDate),
              style: AppTypography.bodyMedium.copyWith(
                color: AppColors.textPrimary,
              ),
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
          style: AppTypography.headlineMedium.copyWith(
            color: AppColors.textPrimary,
            fontWeight: AppTypography.fontWeightBold,
          ),
        ),
        AppSpacing.gapVerticalSm,
        Text(
          alert.message,
          style: AppTypography.bodyLarge.copyWith(
            height: AppTypography.lineHeightRelaxed,
            color: AppColors.textPrimary,
            fontSize: 16,
          ),
        ),
        // 스냅샷 이미지 (있으면)
        if (alert.snapshotUrl.isNotEmpty) ...[
          const SizedBox(height: 20),
          Text(
            '캡처 이미지',
            style: AppTypography.headlineMedium.copyWith(
              color: AppColors.textPrimary,
              fontWeight: AppTypography.fontWeightBold,
            ),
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
                  child: Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.broken_image, size: 48, color: AppColors.textMuted),
                        AppSpacing.gapVerticalSm,
                        Text(
                          '이미지를 불러올 수 없습니다',
                          style: AppTypography.bodySmall.copyWith(
                            color: AppColors.textMuted,
                          ),
                        ),
                      ],
                    ),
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
