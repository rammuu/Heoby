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
    } else if (type.contains('intruder') || type.contains('사람')) {
      return '침입자 감지';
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
    DateTime parsedDate;

    try {
      parsedDate = DateTime.parse(alert.occurredAt);
    } catch (e) {
      parsedDate = DateTime.now();
    }
    final formattedDate = DateFormat(
      'yyyy. MM. dd. a hh:mm:ss',
      'ko',
    ).format(parsedDate);

    final ReadIcon = alert.isRead ? Icons.mark_email_read : Icons.mark_email_unread;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              padding: const EdgeInsets.all(14),
              // decoration: BoxDecoration(
              //   // shape: BoxShape.circle,
              //   // color: _getLevelBackgroundColor(),
              // ),
              child: Text(
                _getTypeIcon(),
                style: const TextStyle(fontSize: 32),
              ),
            ),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 12,
                          vertical: 6,
                        ),
                        decoration: BoxDecoration(
                          color: _getLevelBackgroundColor(),
                          borderRadius: AppSpacing.borderRadiusFull,
                          border: Border.all(
                            color: _getLevelColor().withOpacity(0.4),
                          ),
                        ),
                        child: Text(
                          _getLevelText(),
                          style: AppTypography.labelMedium.copyWith(
                            fontWeight: AppTypography.fontWeightExtraBold,
                            color: _getLevelColor().withOpacity(0.9),
                          ),
                        ),
                      ),
                      const SizedBox(width: 8),
                      // Container(
                      //   padding: const EdgeInsets.symmetric(
                      //     horizontal: 10,
                      //     vertical: 6,
                      //   ),
                      //   decoration: BoxDecoration(
                      //     color: AppColors.surfaceAlt,
                      //     borderRadius: AppSpacing.borderRadiusFull,
                      //     border: Border.all(color: AppColors.borderLight),
                      //   ),
                      //   child: Row(
                      //     children: [
                      //       Icon(
                      //         ReadIcon,
                      //         size: 14,
                      //         color: alert.isRead
                      //             ? AppColors.textMuted
                      //             : AppColors.danger,
                      //       ),
                      //       const SizedBox(width: 4),
                      //       // Text(
                      //       //   alert.isRead ? '읽음' : '읽지 않음',
                      //       //   style: AppTypography.bodySmall.copyWith(
                      //       //     color: AppColors.textMuted,
                      //       //     fontWeight: FontWeight.w600,
                      //       //   ),
                      //       // ),
                      //     ],
                      //   ),
                      // ),
                    ],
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
        Container(
          width: double.infinity,
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: AppColors.surfaceAlt,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: AppColors.borderLight),
          ),
          child: Column(
            children: [
              Row(
                children: [
                  Icon(
                    Icons.location_on,
                    size: AppSpacing.iconMd,
                    color: AppColors.textSecondary,
                  ),
                  AppSpacing.gapHorizontalSm,
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '허수아비 이름',
                        style: AppTypography.caption.copyWith(
                          color: AppColors.textMuted,
                        ),
                      ),
                      Text(
                        alert.heobyName,
                        style: AppTypography.bodyMedium.copyWith(
                          fontWeight: FontWeight.w600,
                          color: AppColors.textPrimary,
                        ),
                      ),
                    ],
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Icon(
                    Icons.map,
                    size: AppSpacing.iconMd,
                    color: AppColors.textSecondary,
                  ),
                  AppSpacing.gapHorizontalSm,
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        '위치 좌표',
                        style: AppTypography.caption.copyWith(
                          color: AppColors.textMuted,
                        ),
                      ),
                      Text(
                        '${alert.location.lat}, ${alert.location.lon}',
                        style: AppTypography.bodyMedium.copyWith(
                          fontWeight: FontWeight.w600,
                          color: AppColors.textPrimary,
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        Row(
          children: [
            Icon(Icons.access_time, size: 16, color: AppColors.textSecondary),
            const SizedBox(width: 8),
            Text(
              formattedDate,
              style: AppTypography.bodyMedium.copyWith(
                color: AppColors.textSecondary,
              ),
            ),
          ],
        ),
        const SizedBox(height: 20),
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
        if (alert.snapshotUrl.isNotEmpty) ...[
          const SizedBox(height: 20),
          Text(
            '첨부 이미지',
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
                        Icon(
                          Icons.broken_image,
                          size: 48,
                          color: AppColors.textMuted,
                        ),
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
