import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/notification/presentation/providers/notification_providers.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';

class NotificationSummary extends ConsumerWidget {
  const NotificationSummary({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final notificationAsync = ref.watch(notificationListProvider);

    return notificationAsync.when(
      data: (notification) {
        final summary = notification.summary;

        return BaseBox(
          title: '알림',
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Expanded(
                  child: AlertCard(
                    label: "긴급",
                    count: summary.criticalUnread,
                    accent: AlertAccent.red,
                    subtitle: "",
                    icon: const Text("🔴"),
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: AlertCard(
                    label: "주의",
                    count: summary.warningUnread,
                    accent: AlertAccent.amber,
                    subtitle: "",
                    icon: const Text("🟡"),
                  ),
                ),
              ],
            ),
          ),
        );
      },
      loading: () => BaseBox(
        title: '알림',
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              Expanded(
                child: AlertCard(
                  label: "긴급",
                  count: 0,
                  accent: AlertAccent.red,
                  subtitle: "",
                  icon: const Text("🔴"),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: AlertCard(
                  label: "주의",
                  count: 0,
                  accent: AlertAccent.amber,
                  subtitle: "",
                  icon: const Text("🟡"),
                ),
              ),
            ],
          ),
        ),
      ),
      error: (error, stack) => BaseBox(
        title: '알림',
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Center(
            child: Text('알림을 불러오는데 실패했습니다', style: TextStyle(color: Colors.grey.shade600)),
          ),
        ),
      ),
    );
  }
}

enum AlertAccent { red, amber }

class AlertCard extends StatelessWidget {
  const AlertCard({
    super.key,
    required this.label,
    required this.count,
    required this.accent,
    required this.subtitle,
    required this.icon,
  });

  final String label;
  final int count;
  final AlertAccent accent;
  final String subtitle;
  final Widget icon;

  bool get has => count > 0;

  // Tailwind 톤 매핑
  ({Color bg, Color border}) _tone() {
    if (has) {
      switch (accent) {
        case AlertAccent.red:
          return (bg: const Color(0xFFFFF1F2), border: const Color(0xFFFECACA));
        case AlertAccent.amber:
          return (bg: const Color(0xFFFFFBEB), border: const Color(0xFFFDE68A));
      }
    }
    return (bg: const Color(0xFFF9FAFB), border: const Color(0xFFE5E7EB));
  }

  ({Color bg, Color fg}) _chip() {
    if (has) {
      switch (accent) {
        case AlertAccent.red:
          return (bg: const Color(0xFFFEE2E2), fg: const Color(0xFFB91C1C));
        case AlertAccent.amber:
          return (bg: const Color(0xFFFEF3C7), fg: const Color(0xFFB45309));
      }
    }
    return (bg: const Color(0xFFF3F4F6), fg: const Color(0xFF6B7280));
  }

  Color _dot() {
    if (!has) return const Color(0xFFD1D5DB);
    switch (accent) {
      case AlertAccent.red:
        return const Color(0xFFEF4444);
      case AlertAccent.amber:
        return const Color(0xFFF59E0B);
    }
  }

  @override
  Widget build(BuildContext context) {
    final tone = _tone();
    final chip = _chip();

    return Opacity(
      opacity: has ? 1.0 : 0.7,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: tone.bg,
          border: Border.all(color: tone.border),
          borderRadius: BorderRadius.circular(16),
        ),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // 왼쪽 섹션
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    icon,
                    const SizedBox(width: 8),
                    Text(
                      label,
                      style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 16, color: Color(0xFF111827)),
                    ),
                  ],
                ),
                const SizedBox(height: 6),
                Text(subtitle, style: const TextStyle(fontSize: 13, color: Color(0xFF4B5563))),
                const SizedBox(height: 12),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                      decoration: BoxDecoration(color: chip.bg, borderRadius: BorderRadius.circular(999)),
                      child: Text(
                        '$count건',
                        style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: chip.fg),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Container(
                      height: 8,
                      width: 8,
                      decoration: BoxDecoration(color: _dot(), shape: BoxShape.circle),
                    ),
                  ],
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
