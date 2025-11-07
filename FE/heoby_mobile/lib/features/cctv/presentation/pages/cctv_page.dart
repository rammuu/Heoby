import 'package:flutter/material.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';
import 'package:heoby_mobile/shared/widgets/box/stats_bar.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';

class CctvData {
  final int id;
  final String name;
  final String location;
  final String status;
  final String lastUpdate;

  const CctvData({
    required this.id,
    required this.name,
    required this.location,
    required this.status,
    required this.lastUpdate,
  });
}

const cctvList = [
  CctvData(id: 1, name: '입구 CCTV', location: '일번 마을 입구', status: '온라인', lastUpdate: '1분 전'),
  CctvData(id: 2, name: '중앙 CCTV', location: '일번 마을 중앙', status: '온라인', lastUpdate: '방금 전'),
  CctvData(id: 3, name: '출구 CCTV', location: '일번 마을 출구', status: '오프라인', lastUpdate: '10분 전'),
  CctvData(id: 4, name: '북쪽 CCTV', location: '이번 마을 북쪽', status: '온라인', lastUpdate: '2분 전'),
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

  @override
  Widget build(BuildContext context) {
    final onlineCount = cctvList.where((c) => c.status == '온라인').length;
    final offlineCount = cctvList.where((c) => c.status == '오프라인').length;

    final statsItems = [
      const StatItem(icon: Icons.videocam, label: '전체', value: 4, color: StatColor.gray),
      StatItem(icon: Icons.videocam, label: '온라인', value: onlineCount, color: StatColor.green),
      StatItem(icon: Icons.videocam_off, label: '오프라인', value: offlineCount, color: StatColor.red),
      const StatItem(icon: Icons.settings, label: '점검 중', value: 0, color: StatColor.yellow),
    ];

    return BaseLayout(
      title: 'CCTV',
      children: [
        // 통계 섹션
        StatsBar(items: statsItems),
        const SizedBox(height: 16),

        // CCTV 피드 화면
        BaseBox(
          title: selectedCctv.name,
          child: Column(
            children: [
              // 비디오 피드
              AspectRatio(
                aspectRatio: 16 / 9,
                child: Container(
                  decoration: BoxDecoration(color: Colors.grey.shade900, borderRadius: BorderRadius.circular(8)),
                  child: Stack(
                    children: [
                      // 카메라 아이콘 중앙
                      Center(
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Icon(Icons.videocam, size: 64, color: Colors.grey.shade600),
                            const SizedBox(height: 16),
                            Text('CCTV 피드', style: TextStyle(fontSize: 18, color: Colors.grey.shade600)),
                            const SizedBox(height: 8),
                            Text(selectedCctv.location, style: TextStyle(fontSize: 14, color: Colors.grey.shade600)),
                            const SizedBox(height: 4),
                            Text(
                              '마지막 업데이트: ${selectedCctv.lastUpdate}',
                              style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
                            ),
                          ],
                        ),
                      ),
                      // 상태 배지 (좌측 상단)
                      Positioned(
                        top: 16,
                        left: 16,
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                          decoration: BoxDecoration(
                            color: selectedCctv.status == '온라인' ? Colors.green.shade500 : Colors.red.shade500,
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Text(
                            selectedCctv.status,
                            style: const TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w600),
                          ),
                        ),
                      ),
                      // 컨트롤 버튼 (하단 중앙)
                      Positioned(
                        bottom: 16,
                        left: 0,
                        right: 0,
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            // 재생/일시정지 버튼
                            Container(
                              decoration: BoxDecoration(color: Colors.white.withOpacity(0.9), shape: BoxShape.circle),
                              child: IconButton(
                                icon: Icon(isPlaying ? Icons.pause : Icons.play_arrow, color: Colors.grey.shade800),
                                onPressed: () {
                                  setState(() {
                                    isPlaying = !isPlaying;
                                  });
                                },
                              ),
                            ),
                            const SizedBox(width: 8),
                            // 전체화면 버튼
                            Container(
                              decoration: BoxDecoration(color: Colors.white.withOpacity(0.9), shape: BoxShape.circle),
                              child: IconButton(
                                icon: Icon(Icons.fullscreen, color: Colors.grey.shade800),
                                onPressed: () {},
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              // 하단 정보
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  border: Border(top: BorderSide(color: Colors.grey.shade200)),
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('위치:', style: TextStyle(fontSize: 14, color: Colors.grey.shade600)),
                          const SizedBox(height: 4),
                          Text(
                            selectedCctv.location,
                            style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600),
                          ),
                        ],
                      ),
                    ),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('상태:', style: TextStyle(fontSize: 14, color: Colors.grey.shade600)),
                          const SizedBox(height: 4),
                          Text(
                            selectedCctv.status,
                            style: TextStyle(
                              fontSize: 14,
                              fontWeight: FontWeight.w600,
                              color: selectedCctv.status == '온라인' ? Colors.green.shade600 : Colors.red.shade600,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 16),

        // CCTV 목록
        BaseBox(
          title: 'CCTV 목록',
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: cctvList.map((cctv) {
                final isSelected = selectedCctv.id == cctv.id;
                return Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: InkWell(
                    onTap: () {
                      setState(() {
                        selectedCctv = cctv;
                      });
                    },
                    child: Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        border: Border.all(
                          color: isSelected ? Colors.blue.shade500 : Colors.grey.shade300,
                          width: isSelected ? 2 : 1,
                        ),
                        borderRadius: BorderRadius.circular(8),
                        color: isSelected ? Colors.blue.shade50 : Colors.transparent,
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
                                    Text(cctv.name, style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
                                    const SizedBox(height: 4),
                                    Text(cctv.location, style: TextStyle(fontSize: 12, color: Colors.grey.shade600)),
                                  ],
                                ),
                              ),
                              Container(
                                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                                decoration: BoxDecoration(
                                  color: cctv.status == '온라인' ? Colors.green.shade100 : Colors.red.shade100,
                                  borderRadius: BorderRadius.circular(12),
                                ),
                                child: Text(
                                  cctv.status,
                                  style: TextStyle(
                                    fontSize: 12,
                                    color: cctv.status == '온라인' ? Colors.green.shade700 : Colors.red.shade700,
                                  ),
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          Text(cctv.lastUpdate, style: TextStyle(fontSize: 12, color: Colors.grey.shade500)),
                        ],
                      ),
                    ),
                  ),
                );
              }).toList(),
            ),
          ),
        ),
        const SizedBox(height: 16),

        // 빠른 기능
        BaseBox(
          title: '빠른 기능',
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              children: [
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton(
                    onPressed: () {},
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.blue.shade500,
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                    ),
                    child: const Text('전체 화면 보기'),
                  ),
                ),
                const SizedBox(height: 8),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton(
                    onPressed: () {},
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                    ),
                    child: const Text('녹화 시작'),
                  ),
                ),
                const SizedBox(height: 8),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton(
                    onPressed: () {},
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                    ),
                    child: const Text('스냅샷 저장'),
                  ),
                ),
                const SizedBox(height: 8),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton(
                    onPressed: () {},
                    style: OutlinedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                    ),
                    child: const Text('설정'),
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}
