import 'package:flutter/material.dart';
import 'package:flutter_naver_map/flutter_naver_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/heoby/presentation/providers/heoby_providers.dart';
import 'package:heoby_mobile/features/map/presentation/widgets/heoby_badge.dart';
import 'package:heoby_mobile/features/map/presentation/widgets/heoby_battery_meter.dart';
import 'package:heoby_mobile/features/map/presentation/widgets/heoby_stat_card.dart';
import 'package:heoby_mobile/features/map/presentation/widgets/heoby_table_row.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';
import 'package:heoby_mobile/shared/widgets/box/table_box.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';

/// 지도 페이지 (허수아비 위치 표시)
class MapPage extends ConsumerStatefulWidget {
  const MapPage({super.key});

  @override
  ConsumerState<MapPage> createState() => _MapPageState();
}

class _MapPageState extends ConsumerState<MapPage> {
  NaverMapController? _mapController;

  @override
  Widget build(BuildContext context) {
    final heobyListAsync = ref.watch(heobyListProvider);
    final selectedHeoby = ref.watch(selectedHeobyProvider);

    // selectedHeoby 변경 감지하여 지도 이동
    ref.listen(selectedHeobyProvider, (previous, next) {
      if (next != null && previous?.id != next.id && _mapController != null) {
        final newLocation = NLatLng(next.location.lat, next.location.lon);

        // 기존 마커 제거
        if (previous != null) {
          _mapController?.deleteOverlay(NOverlayInfo(type: NOverlayType.marker, id: previous.id));
        }

        // 새 마커 추가
        final marker = NMarker(
          id: next.id,
          position: newLocation,
          caption: NOverlayCaption(text: next.name),
        );
        _mapController?.addOverlay(marker);

        // 카메라 이동
        _mapController?.updateCamera(
          NCameraUpdate.scrollAndZoomTo(target: newLocation, zoom: 15),
        );
      }
    });

    return heobyListAsync.when(
      data: (heobyList) {
        if (heobyList.isEmpty) {
          return BaseLayout(
            title: '지도',
            children: [
              Container(
                padding: const EdgeInsets.all(40),
                child: const Center(child: Text('등록된 허수아비가 없습니다')),
              ),
            ],
          );
        }

        if (selectedHeoby == null) {
          return BaseLayout(
            title: '지도',
            children: [
              Container(
                padding: const EdgeInsets.all(40),
                child: const Center(child: Text('선택한 허수아비가 없습니다')),
              ),
            ],
          );
        }

        final heobyLocation = NLatLng(selectedHeoby.location.lat, selectedHeoby.location.lon);

        return BaseLayout(
          title: '지도',
          children: [
            // 지도 섹션
            Container(
              height: MediaQuery.of(context).size.height * 0.5,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(12),
                boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.1), blurRadius: 8, offset: const Offset(0, 2))],
              ),
              clipBehavior: Clip.antiAlias,
              child: Stack(
                children: [
                  // 네이버 맵
                  NaverMap(
                    options: NaverMapViewOptions(
                      initialCameraPosition: NCameraPosition(target: heobyLocation, zoom: 15),
                    ),
                    onMapReady: (controller) {
                      _mapController = controller;
                      final marker = NMarker(
                        id: selectedHeoby.id,
                        position: heobyLocation,
                        caption: NOverlayCaption(text: selectedHeoby.name),
                      );
                      controller.addOverlay(marker);
                    },
                  ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            // 허수아비 목록
            TableBox(
              title: '허수아비 목록',
              header: const ['이름', '상태', '주인', '업데이트'],
              child: Column(
                children: heobyList.asMap().entries.map((entry) {
                  final index = entry.key;
                  final heoby = entry.value;
                  return Column(
                    children: [
                      if (index > 0) Divider(height: 1, color: Colors.grey.shade200),
                      GestureDetector(
                        onTap: () {
                          ref.read(selectedHeobyProvider.notifier).select(heoby.id);
                        },
                        child: HeobyTableRow(
                          name: heoby.name,
                          status: heoby.status,
                          master: heoby.ownerName,
                          date: heoby.updatedAt.length >= 10
                              ? heoby.updatedAt.substring(5, 10).replaceAll('-', '.')
                              : heoby.updatedAt,
                        ),
                      ),
                    ],
                  );
                }).toList(),
              ),
            ),
            const SizedBox(height: 16),
            // 허수아비 상세 정보
            BaseBox(
              title: '${selectedHeoby.name} 상세 정보',
              child: Padding(
                padding: const EdgeInsets.all(20),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // 헤더: 이름 + 상태 배지
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(selectedHeoby.name, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
                        HeobyBadge(
                          label: selectedHeoby.status,
                          color: selectedHeoby.status == '정상'
                              ? Colors.green
                              : selectedHeoby.status == '주의'
                              ? Colors.orange
                              : Colors.red,
                        ),
                      ],
                    ),
                    const SizedBox(height: 20),
                    // 핵심 지표
                    Wrap(
                      spacing: 12,
                      runSpacing: 12,
                      children: [
                        HeobyStatCard(label: 'ID', value: selectedHeoby.id.substring(0, 8)),
                        HeobyStatCard(label: '주인', value: selectedHeoby.ownerName),
                        HeobyStatCard(
                          label: '업데이트',
                          value: selectedHeoby.updatedAt.length >= 10
                              ? selectedHeoby.updatedAt.substring(5, 10).replaceAll('-', '.')
                              : selectedHeoby.updatedAt,
                        ),
                        const HeobyStatCard(label: '온도', value: '-'),
                        const HeobyStatCard(label: '습도', value: '-'),
                        const HeobyBatteryMeter(label: '배터리', percent: 0),
                      ],
                    ),
                    const SizedBox(height: 20),
                    // 위치
                    Container(
                      padding: const EdgeInsets.only(top: 16),
                      decoration: BoxDecoration(
                        border: Border(top: BorderSide(color: Colors.grey.shade300)),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            '위치',
                            style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600, color: Colors.grey),
                          ),
                          const SizedBox(height: 8),
                          Row(
                            children: [
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text('위도', style: TextStyle(fontSize: 11, color: Colors.grey.shade600)),
                                    Text(
                                      selectedHeoby.location.lat.toStringAsFixed(6),
                                      style: const TextStyle(fontFamily: 'monospace'),
                                    ),
                                  ],
                                ),
                              ),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text('경도', style: TextStyle(fontSize: 11, color: Colors.grey.shade600)),
                                    Text(
                                      selectedHeoby.location.lon.toStringAsFixed(6),
                                      style: const TextStyle(fontFamily: 'monospace'),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        );
      },
      loading: () => BaseLayout(
        title: '지도',
        children: [
          Container(
            padding: const EdgeInsets.all(40),
            child: const Center(child: CircularProgressIndicator()),
          ),
        ],
      ),
      error: (error, stack) => BaseLayout(
        title: '지도',
        children: [
          Container(
            padding: const EdgeInsets.all(40),
            child: Center(child: Text('오류: $error')),
          ),
        ],
      ),
    );
  }
}
