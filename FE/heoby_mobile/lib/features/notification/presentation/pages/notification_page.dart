import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:heoby_mobile/features/notification/presentation/providers/notification_providers.dart';
import 'package:heoby_mobile/features/notification/presentation/widgets/notification_list_item.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';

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
          color: Colors.white,
          child: Column(
            children: [
              // 필터 버튼
              Padding(
                padding: const EdgeInsets.all(16),
                child: Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    _buildFilterButton('전체', FilterType.all, Colors.blue),
                    _buildFilterButton('긴급', FilterType.emergency, Colors.red),
                    _buildFilterButton('주의', FilterType.warning, Colors.orange),
                    _buildFilterButton('읽지 않음', FilterType.unread, Colors.blue),
                  ],
                ),
              ),
              // 알림 목록
              SizedBox(
                height: 400,
                child: notificationAsync.when(
                  data: (notification) {
                    final filteredAlerts = _getFilteredAlerts(notification.alerts);

                    if (filteredAlerts.isEmpty) {
                      return Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.mail_outline, size: 48, color: Colors.grey.shade300),
                            const SizedBox(height: 16),
                            Text('알림이 없습니다', style: TextStyle(color: Colors.grey.shade500)),
                          ],
                        ),
                      );
                    }

                    return ListView.separated(
                      itemCount: filteredAlerts.length,
                      separatorBuilder: (context, index) => Divider(height: 1, color: Colors.grey.shade100),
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
                        Icon(Icons.error_outline, size: 48, color: Colors.red.shade300),
                        const SizedBox(height: 16),
                        Text('알림을 불러오는데 실패했습니다', style: TextStyle(color: Colors.grey.shade700)),
                        const SizedBox(height: 8),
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
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
        decoration: BoxDecoration(
          color: isSelected ? color : Colors.white,
          border: Border.all(color: isSelected ? color : color.withOpacity(0.3)),
          borderRadius: BorderRadius.circular(8),
        ),
        child: Text(
          label,
          style: TextStyle(
            fontSize: 12,
            color: isSelected ? Colors.white : color,
            fontWeight: isSelected ? FontWeight.w600 : FontWeight.normal,
          ),
        ),
      ),
    );
  }
}
