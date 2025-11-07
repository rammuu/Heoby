import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:heoby_mobile/features/notification/presentation/providers/notification_providers.dart';
import 'package:heoby_mobile/features/notification/presentation/widgets/notification_list_item.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';
import 'package:heoby_mobile/core/theme/theme.dart';

enum FilterType { all, emergency, warning, unread }

/// 알림 페이지
class NotificationPage extends ConsumerStatefulWidget {
  const NotificationPage({super.key});

  @override
  ConsumerState<NotificationPage> createState() => _NotificationPageState();
}

class _NotificationPageState extends ConsumerState<NotificationPage> {
  FilterType filter = FilterType.all;

  List<NotificationAlertEntity> _getFilteredAlerts(List<NotificationAlertEntity> alerts) {
    return alerts.where((alert) {
      switch (filter) {
        case FilterType.all:
          return true;
        case FilterType.emergency:
          return alert.level.toLowerCase() == 'critical' || alert.level.toLowerCase() == 'emergency';
        case FilterType.warning:
          return alert.level.toLowerCase() == 'warning';
        case FilterType.unread:
          return !alert.isRead;
      }
    }).toList();
  }

  @override
  Widget build(BuildContext context) {
    final notificationAsync = ref.watch(notificationListProvider);

    return BaseLayout(
      title: '알림',
      children: [
        Container(
          color: AppColors.surface,
          child: Column(
            children: [
              // 필터 버튼
              Padding(
                padding: AppSpacing.paddingLg,
                child: Wrap(
                  spacing: AppSpacing.sm,
                  runSpacing: AppSpacing.sm,
                  children: [
                    _buildFilterButton('전체', FilterType.all, AppColors.info),
                    _buildFilterButton('긴급', FilterType.emergency, AppColors.danger),
                    _buildFilterButton('주의', FilterType.warning, AppColors.warning),
                    _buildFilterButton('읽지 않음', FilterType.unread, AppColors.info),
                  ],
                ),
              ),
              // 알림 목록
              SizedBox(
                height: MediaQuery.of(context).size.height * 0.5,
                child: notificationAsync.when(
                  data: (notification) {
                    final filteredAlerts = _getFilteredAlerts(notification.alerts);

                    if (filteredAlerts.isEmpty) {
                      return Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.mail_outline, size: AppSpacing.iconXl2, color: AppColors.border),
                            AppSpacing.gapVerticalLg,
                            Text('알림이 없습니다', style: AppTypography.bodyMedium.copyWith(color: AppColors.textMuted)),
                          ],
                        ),
                      );
                    }

                    return ListView.separated(
                      itemCount: filteredAlerts.length,
                      separatorBuilder: (context, index) => Divider(height: 1, color: AppColors.borderLight),
                      itemBuilder: (context, index) {
                        final alert = filteredAlerts[index];
                        return NotificationListItem(alert: alert);
                      },
                    );
                  },
                  loading: () => const Center(child: CircularProgressIndicator()),
                  error: (error, stack) => Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.error_outline, size: AppSpacing.iconXl2, color: AppColors.dangerLight),
                        AppSpacing.gapVerticalLg,
                        Text('알림을 불러오는데 실패했습니다', style: AppTypography.bodyMedium.copyWith(color: AppColors.textSecondary)),
                        AppSpacing.gapVerticalSm,
                        TextButton(
                          onPressed: () => ref.invalidate(notificationListProvider),
                          child: const Text('다시 시도'),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildFilterButton(String label, FilterType type, Color color) {
    final isSelected = filter == type;
    return InkWell(
      onTap: () => setState(() => filter = type),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.xs + 2),
        decoration: BoxDecoration(
          color: isSelected ? color : AppColors.surface,
          border: Border.all(color: isSelected ? color : color.withValues(alpha: 0.3)),
          borderRadius: AppSpacing.borderRadiusSm,
        ),
        child: Text(
          label,
          style: AppTypography.labelSmall.copyWith(
            color: isSelected ? AppColors.textOnPrimary : color,
            fontWeight: isSelected ? AppTypography.fontWeightSemiBold : AppTypography.fontWeightRegular,
          ),
        ),
      ),
    );
  }
}
