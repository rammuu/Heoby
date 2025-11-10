import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:heoby_mobile/core/theme/theme.dart';
import 'package:heoby_mobile/features/heoby/domain/entities/heoby_entity.dart';
import 'package:heoby_mobile/features/map/presentation/widgets/heoby_battery_meter.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';
import 'package:intl/intl.dart';

class HeobyDetailPanel extends StatelessWidget {
  const HeobyDetailPanel({super.key, required this.heoby});

  final HeobyEntity heoby;

  @override
  Widget build(BuildContext context) {
    final parsedDate = _parseDate(heoby.updatedAt);
    final relativeText = _relativeTime(parsedDate);
    final absoluteText = _formatAbsolute(parsedDate, heoby.updatedAt);

    return BaseBox(
      title: '${heoby.name} 상세 정보',
      padding: AppSpacing.paddingXl,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Expanded(
                child: _InfoCard(
                  icon: Icons.person_outline_rounded,
                  label: '주인',
                  value: heoby.ownerName,
                ),
              ),
              AppSpacing.gapHorizontalMd,
              Expanded(
                child: _InfoCard(
                  icon: Icons.home_outlined,
                  label: '위치',
                  value: _resolveAddress(),
                ),
              ),
            ],
          ),
          AppSpacing.gapVerticalMd,
          Row(
            children: [
              Expanded(
                child: _InfoCard(
                  icon: Icons.refresh,
                  label: '업데이트',
                  value: '$relativeText · $absoluteText',
                ),
              ),
              AppSpacing.gapHorizontalMd,
              const Expanded(child: _BatteryCard()),
            ],
          ),
          AppSpacing.gapVerticalMd,
          Row(
            children: const [
              Expanded(
                child: _MetricCard(
                  icon: Icons.thermostat_outlined,
                  label: '온도',
                  value: '-',
                ),
              ),
              SizedBox(width: AppSpacing.md),
              Expanded(
                child: _MetricCard(
                  icon: Icons.water_drop_outlined,
                  label: '습도',
                  value: '-',
                ),
              ),
            ],
          ),
          AppSpacing.gapVerticalMd,
          Row(
            children: [
              Expanded(
                child: _CoordinateCard(
                  label: '위도',
                  value: heoby.location.lat.toStringAsFixed(6),
                ),
              ),
              AppSpacing.gapHorizontalMd,
              Expanded(
                child: _CoordinateCard(
                  label: '경도',
                  value: heoby.location.lon.toStringAsFixed(6),
                ),
              ),
            ],
          ),
          AppSpacing.gapVerticalMd,
          _InfoCard(
            icon: Icons.badge_outlined,
            label: 'ID',
            value: heoby.id.substring(0, 8),
          ),
        ],
      ),
    );
  }

  DateTime? _parseDate(String dateStr) {
    try {
      return DateTime.parse(dateStr).toLocal();
    } catch (_) {
      return null;
    }
  }

  String _relativeTime(DateTime? date) {
    if (date == null) return '알 수 없음';
    final diff = DateTime.now().difference(date);
    if (diff.inMinutes < 1) return '방금 전';
    if (diff.inMinutes < 60) return '${diff.inMinutes}분 전';
    if (diff.inHours < 24) return '${diff.inHours}시간 전';
    if (diff.inDays < 7) return '${diff.inDays}일 전';
    if (diff.inDays < 30) return '${diff.inDays ~/ 7}주 전';
    if (diff.inDays < 365) return '${diff.inDays ~/ 30}개월 전';
    return '${diff.inDays ~/ 365}년 전';
  }

  String _formatAbsolute(DateTime? date, String fallback) {
    if (date == null) return fallback;
    return DateFormat('yyyy.MM.dd HH:mm').format(date);
  }

  String _resolveAddress() {
    // TODO: 위치명 데이터가 생기면 교체합니다.
    return '주소 정보 없음';
  }
}

class _InfoCard extends StatelessWidget {
  const _InfoCard({
    required this.icon,
    required this.label,
    required this.value,
  });

  final IconData icon;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: AppColors.surfaceAlt,
        borderRadius: AppSpacing.borderRadiusLg,
        border: Border.all(color: AppColors.borderLight),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(icon, size: AppSpacing.iconSm, color: AppColors.textMuted),
              AppSpacing.gapHorizontalSm,
              Text(
                label,
                style: AppTypography.labelSmall.copyWith(color: AppColors.textMuted),
              ),
            ],
          ),
          AppSpacing.gapVerticalSm,
          Text(
            value,
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
            style: AppTypography.titleSmall.copyWith(
              fontWeight: AppTypography.fontWeightSemiBold,
              color: AppColors.textPrimary,
            ),
          ),
        ],
      ),
    );
  }
}

class _BatteryCard extends StatelessWidget {
  const _BatteryCard();

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: AppColors.surfaceAlt,
        borderRadius: AppSpacing.borderRadiusLg,
        border: Border.all(color: AppColors.borderLight),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.battery_charging_full_outlined, size: AppSpacing.iconSm, color: AppColors.textMuted),
              AppSpacing.gapHorizontalSm,
              Text(
                '배터리',
                style: AppTypography.labelSmall.copyWith(color: AppColors.textMuted),
              ),
            ],
          ),
          AppSpacing.gapVerticalSm,
          const HeobyBatteryMeter(label: '', percent: 0),
        ],
      ),
    );
  }
}

class _MetricCard extends StatelessWidget {
  const _MetricCard({
    required this.icon,
    required this.label,
    required this.value,
  });

  final IconData icon;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(AppSpacing.lg),
      decoration: BoxDecoration(
        borderRadius: AppSpacing.borderRadiusLg,
        border: Border.all(color: AppColors.borderLight),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(icon, size: AppSpacing.iconSm, color: AppColors.textMuted),
              AppSpacing.gapHorizontalSm,
              Text(
                label,
                style: AppTypography.labelSmall.copyWith(color: AppColors.textMuted),
              ),
            ],
          ),
          AppSpacing.gapVerticalSm,
          Text(
            value,
            style: AppTypography.titleMedium.copyWith(
              fontWeight: AppTypography.fontWeightBold,
              color: AppColors.textPrimary,
            ),
          ),
        ],
      ),
    );
  }
}

class _CoordinateCard extends StatelessWidget {
  const _CoordinateCard({
    required this.label,
    required this.value,
  });

  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        borderRadius: AppSpacing.borderRadiusLg,
        border: Border.all(color: AppColors.borderLight),
      ),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(label, style: AppTypography.caption.copyWith(color: AppColors.textMuted)),
                AppSpacing.gapVerticalXs,
                Text(
                  value,
                  style: AppTypography.titleSmall.copyWith(fontFeatures: const [FontFeature.tabularFigures()]),
                ),
              ],
            ),
          ),
          IconButton(
            icon: const Icon(Icons.copy, size: AppSpacing.iconSm),
            color: AppColors.textMuted,
            onPressed: () {
              Clipboard.setData(ClipboardData(text: value));
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text('$label 값을 복사했어요')),
              );
            },
          ),
        ],
      ),
    );
  }
}
