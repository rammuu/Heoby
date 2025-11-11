import 'package:flutter/material.dart';
import 'package:heoby_mobile/core/theme/theme.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';
import 'package:heoby_mobile/shared/widgets/box/stats_bar.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';

class CctvData {
  final int id;
  final String name;
  final String location;
  final String status;
  final String lastUpdate;

  CctvData({
    required this.id,
    required this.name,
    required this.location,
    required this.status,
    required this.lastUpdate,
  });
}

final cctvList = [
  CctvData(id: 1, name: '입구 CCTV', location: '일번 마을 입구', status: '온라인', lastUpdate: '1분 전'),
  CctvData(id: 2, name: '중앙 CCTV', location: '일번 마을 중앙', status: '온라인', lastUpdate: '방금 전'),
  CctvData(id: 3, name: '출구 CCTV', location: '일번 마을 출구', status: '오프라인', lastUpdate: '10분 전'),
  CctvData(id: 4, name: '북쪽 CCTV', location: '이번 마을 북쪽', status: '온라인', lastUpdate: '2분 전'),
  CctvData(id: 5, name: '남쪽 CCTV', location: '이번 마을 남쪽', status: '온라인', lastUpdate: '3분 전'),
  CctvData(id: 6, name: '동쪽 CCTV', location: '삼번 마을 동쪽', status: '온라인', lastUpdate: '1분 전'),
  CctvData(id: 7, name: '서쪽 CCTV', location: '삼번 마을 서쪽', status: '온라인', lastUpdate: '4분 전'),
];

/// CCTV 페이지 (카메라 피드)
class CctvPage extends StatefulWidget {
  const CctvPage({super.key});

  @override
  State<CctvPage> createState() => _CctvPageState();
}

class _CctvPageState extends State<CctvPage> {
  CctvData selectedCctv = cctvList[0];
  bool isPlaying = true;
  String connectionStatus = 'disconnected'; // connecting, connected, disconnected, failed

  @override
  Widget build(BuildContext context) {
    final onlineCount = cctvList.where((c) => c.status == '온라인').length;
    final offlineCount = cctvList.where((c) => c.status == '오프라인').length;

    final statsItems = [
      StatItem(icon: Icons.videocam, label: '온라인', value: onlineCount, color: StatColor.green),
      StatItem(icon: Icons.videocam_off, label: '오프라인', value: offlineCount, color: StatColor.red),
    ];

    return BaseLayout(
      title: 'CCTV',
      children: [
        // 통계 섹션
        StatsBar(items: statsItems),
        AppSpacing.gapVerticalLg,

        // CCTV 피드 화면
        BaseBox(
          title: selectedCctv.name,
          padding: EdgeInsets.all(0),
          child: Column(
            children: [
              // 비디오 피드
              AspectRatio(
                aspectRatio: 16 / 9,
                child: Container(
                  decoration: BoxDecoration(
                    color: const Color(0xFF1F1F1F),
                    borderRadius: BorderRadius.only(
                      bottomLeft: Radius.circular(AppSpacing.md),
                      bottomRight: Radius.circular(AppSpacing.md),
                    ),
                  ),
                  child: Stack(
                    children: [
                      // 스트림 없을 때 플레이스홀더
                      if (connectionStatus != 'connected')
                        Center(
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(
                                Icons.videocam,
                                size: AppSpacing.iconXl2,
                                color: AppColors.textMuted,
                              ),
                              AppSpacing.gapVerticalLg,
                              Text(
                                connectionStatus == 'connecting' ? '연결 중...' : 'CCTV 피드',
                                style: AppTypography.titleMedium.copyWith(
                                  color: AppColors.textMuted,
                                ),
                              ),
                              AppSpacing.gapVerticalSm,
                              Text(
                                selectedCctv.location,
                                style: AppTypography.bodySmall.copyWith(
                                  color: AppColors.textMuted,
                                ),
                              ),
                              AppSpacing.gapVerticalXs,
                              Text(
                                connectionStatus == 'failed'
                                    ? '연결 실패'
                                    : connectionStatus == 'connecting'
                                    ? '연결 시도 중...'
                                    : '연결 대기 중',
                                style: AppTypography.caption.copyWith(
                                  color: AppColors.textMuted,
                                ),
                              ),
                            ],
                          ),
                        ),
                      // 상태 배지 (좌측 상단)
                      Positioned(
                        top: AppSpacing.lg,
                        left: AppSpacing.lg,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: AppSpacing.md,
                            vertical: AppSpacing.xs + 2,
                          ),
                          decoration: BoxDecoration(
                            color: connectionStatus == 'connected'
                                ? AppColors.success
                                : connectionStatus == 'connecting'
                                ? AppColors.warning
                                : AppColors.danger,
                            borderRadius: BorderRadius.circular(AppSpacing.radiusXl),
                          ),
                          child: Text(
                            connectionStatus == 'connected'
                                ? '연결됨'
                                : connectionStatus == 'connecting'
                                ? '연결 중'
                                : '연결 안됨',
                            style: AppTypography.caption.copyWith(
                              color: AppColors.textOnPrimary,
                              fontWeight: AppTypography.fontWeightSemiBold,
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
        AppSpacing.gapVerticalLg,

        // CCTV 목록
        BaseBox(
          title: 'CCTV 목록',
          padding: EdgeInsetsGeometry.all(0),
          child: SizedBox(
            height: MediaQuery.of(context).size.height * 0.4,
            child: ListView.separated(
              padding: AppSpacing.paddingLg,
              itemCount: cctvList.length,
              separatorBuilder: (context, index) => AppSpacing.gapVerticalMd,
              itemBuilder: (context, index) {
                final cctv = cctvList[index];
                final isSelected = selectedCctv.id == cctv.id;

                return InkWell(
                  onTap: () {
                    setState(() {
                      selectedCctv = cctv;
                    });
                  },
                  child: Container(
                    padding: AppSpacing.paddingMd,
                    decoration: BoxDecoration(
                      border: Border.all(
                        color: isSelected ? AppColors.info : AppColors.border,
                        width: isSelected ? 2 : 1,
                      ),
                      borderRadius: AppSpacing.borderRadiusMd,
                      color: isSelected ? AppColors.info.withValues(alpha: 0.05) : Colors.transparent,
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    cctv.name,
                                    style: AppTypography.bodyLarge.copyWith(
                                      fontWeight: AppTypography.fontWeightSemiBold,
                                    ),
                                  ),
                                  AppSpacing.gapVerticalXs,
                                  Text(
                                    cctv.location,
                                    style: AppTypography.bodySmall.copyWith(
                                      color: AppColors.textSecondary,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: AppSpacing.sm,
                                vertical: AppSpacing.xs,
                              ),
                              decoration: BoxDecoration(
                                color: cctv.status == '온라인'
                                    ? AppColors.successLight.withValues(alpha: 0.2)
                                    : AppColors.dangerLight.withValues(alpha: 0.2),
                                borderRadius: BorderRadius.circular(AppSpacing.radiusMd),
                              ),
                              child: Text(
                                cctv.status,
                                style: AppTypography.caption.copyWith(
                                  color: cctv.status == '온라인' ? AppColors.successDark : AppColors.dangerDark,
                                ),
                              ),
                            ),
                          ],
                        ),
                        AppSpacing.gapVerticalSm,
                        Text(
                          cctv.lastUpdate,
                          style: AppTypography.caption.copyWith(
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
        ),
      ],
    );
  }
}
