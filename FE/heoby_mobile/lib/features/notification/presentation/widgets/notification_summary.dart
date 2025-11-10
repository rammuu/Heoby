import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/core/theme/theme.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:heoby_mobile/features/notification/presentation/providers/notification_providers.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';
import 'package:intl/intl.dart';

class NotificationSummary extends ConsumerWidget {
  const NotificationSummary({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final notificationAsync = ref.watch(notificationListProvider);

    return notificationAsync.when(
      data: (notification) => _NotificationSummaryView(notification: notification),
      loading: () => const _NotificationSummarySkeleton(),
      error: (error, stack) => const _NotificationSummaryError(),
    );
  }
}

class _NotificationSummaryView extends StatelessWidget {
  const _NotificationSummaryView({required this.notification});

  final NotificationEntity notification;

  @override
  Widget build(BuildContext context) {
    final summary = notification.summary;
    final latestAlert = notification.alerts.isNotEmpty ? notification.alerts.first : null;
    final unreadText = summary.totalUnread > 0 ? '읽지 않은 알림 ${summary.totalUnread}건' : '모든 알림을 확인했어요';

    return AspectRatio(
      aspectRatio: 1,
      child: BaseBox(
        title: '최근 알림',
        padding: const EdgeInsets.fromLTRB(12, 8, 12, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: NotificationSummaryChip(
                    label: '긴급',
                    count: summary.criticalUnread,
                    accent: AlertAccent.red,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: NotificationSummaryChip(
                    label: '주의',
                    count: summary.warningUnread,
                    accent: AlertAccent.amber,
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class NotificationSummaryChip extends StatelessWidget {
  const NotificationSummaryChip({
    super.key,
    required this.label,
    required this.count,
    required this.accent,
  });

  final String label;
  final int count;
  final AlertAccent accent;

  @override
  Widget build(BuildContext context) {
    final palette = _alertPalette(accent);
    final bool isZero = count == 0;

    return AnimatedOpacity(
      duration: const Duration(milliseconds: 200),
      opacity: isZero ? 0.5 : 1,
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: palette.bg,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: palette.border),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                // Container(
                //   width: 32,
                //   height: 32,
                //   decoration: BoxDecoration(color: palette.iconBg, shape: BoxShape.circle),
                //   alignment: Alignment.center,
                //   child: Text(accent == AlertAccent.red ? '🔴' : '🟡'),
                // ),
                // const SizedBox(width: 12),
                Text(
                  label,
                  style: AppTypography.labelLarge.copyWith(
                    fontWeight: AppTypography.fontWeightSemiBold,
                    color: palette.text,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            Text(
              '$count건',
              style: AppTypography.headlineSmall.copyWith(
                fontWeight: FontWeight.w700,
                color: palette.text,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _NotificationSummarySkeleton extends StatelessWidget {
  const _NotificationSummarySkeleton();

  @override
  Widget build(BuildContext context) {
    return AspectRatio(
      aspectRatio: 1,
      child: BaseBox(
        title: '최근 알림',
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Container(
              height: 20,
              width: 120,
              decoration: BoxDecoration(
                color: AppColors.borderLight,
                borderRadius: BorderRadius.circular(6),
              ),
            ),
            const SizedBox(height: 16),
            Expanded(
              child: Container(
                decoration: BoxDecoration(
                  color: AppColors.borderLight.withOpacity(0.5),
                  borderRadius: BorderRadius.circular(16),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _NotificationSummaryError extends StatelessWidget {
  const _NotificationSummaryError();

  @override
  Widget build(BuildContext context) {
    return AspectRatio(
      aspectRatio: 1,
      child: BaseBox(
        title: '최근 알림',
        padding: const EdgeInsets.all(16),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.error_outline, color: AppColors.danger, size: 32),
            const SizedBox(height: 12),
            Text(
              '알림을 불러오지 못했어요',
              style: AppTypography.bodyMedium.copyWith(color: AppColors.textSecondary),
            ),
          ],
        ),
      ),
    );
  }
}

enum AlertAccent { red, amber }

({Color bg, Color border, Color iconBg, Color badgeBg, Color text}) _alertPalette(AlertAccent accent) {
  switch (accent) {
    case AlertAccent.red:
      return (
        bg: const Color(0xFFFFF5F5),
        border: const Color(0xFFFECACA),
        iconBg: const Color(0xFFFFE4E6),
        badgeBg: const Color(0xFFFFE4E6),
        text: const Color(0xFFB91C1C),
      );
    case AlertAccent.amber:
      return (
        bg: const Color(0xFFFFFBEB),
        border: const Color(0xFFFDE68A),
        iconBg: const Color(0xFFFFF3C7),
        badgeBg: const Color(0xFFFFF3C7),
        text: const Color(0xFFB45309),
      );
  }
}

AlertAccent _accentFromLevel(String level) {
  final normalized = level.toLowerCase();
  if (normalized == 'critical' || normalized == 'emergency') {
    return AlertAccent.red;
  }
  return AlertAccent.amber;
}

String _formatTimestamp(String timestamp) {
  try {
    final date = DateTime.parse(timestamp).toLocal();
    return DateFormat('M월 d일 HH:mm').format(date);
  } catch (_) {
    return timestamp;
  }
}
