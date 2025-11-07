import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/heoby/presentation/providers/heoby_providers.dart';
import 'package:heoby_mobile/shared/widgets/box/table_box.dart';

/// 허수아비 목록 테이블
class HeobyTable extends ConsumerWidget {
  const HeobyTable({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final heobyList = ref.watch(heobyListProvider);

    return heobyList.when(
      data: (heobys) {
        if (heobys.isEmpty) {
          return TableBox(
            title: '허수아비 목록',
            header: const ['이름', '상태', '주인', '업데이트'],
            child: const Center(
              child: Padding(padding: EdgeInsets.all(20), child: Text('등록된 허수아비가 없습니다')),
            ),
          );
        }

        return TableBox(
          title: '허수아비 목록',
          header: const ['이름', '상태', '주인', '업데이트'],
          child: ListView.separated(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            itemCount: heobys.length,
            separatorBuilder: (_, __) => const Divider(height: 1),
            itemBuilder: (context, index) {
              final heoby = heobys[index];

              return GestureDetector(
                onTap: () => {ref.read(selectedHeobyProvider.notifier).select(heoby.id)},
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
                  child: Row(
                    children: [
                      // 이름 (flex: 3)
                      Expanded(
                        flex: 3,
                        child: Row(
                          children: [
                            Icon(
                              heoby.isOwner ? Icons.person : Icons.group,
                              color: heoby.isOwner ? Colors.blue : Colors.grey,
                              size: 20,
                            ),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                heoby.name,
                                style: TextStyle(
                                  fontWeight: heoby.isOwner ? FontWeight.bold : FontWeight.normal,
                                ),
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                          ],
                        ),
                      ),
                      // 상태 (flex: 2)
                      Expanded(
                        flex: 2,
                        child: Text(
                          heoby.status,
                          textAlign: TextAlign.center,
                          // style: TextStyle(color: heoby.isActive ? Colors.green : Colors.red),
                        ),
                      ),
                      // 주인 (flex: 3)
                      Expanded(
                        flex: 3,
                        child: Text(
                          heoby.ownerName,
                          textAlign: TextAlign.center,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                      // 업데이트 (flex: 2)
                      Expanded(
                        flex: 2,
                        child: Text(
                          heoby.updatedAt,
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontSize: 11, color: Colors.grey),
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                    ],
                  ),
                ),
              );
            },
          ),
        );
      },
      loading: () => TableBox(
        title: '허수아비 목록',
        header: const ['이름', '상태', '주인', '업데이트'],
        child: const Center(
          child: Padding(padding: EdgeInsets.all(20), child: CircularProgressIndicator()),
        ),
      ),
      error: (error, stack) => TableBox(
        title: '허수아비 목록',
        header: const ['이름', '상태', '주인', '업데이트'],
        child: Center(
          child: Padding(padding: const EdgeInsets.all(20), child: Text('불러오기 실패: $error')),
        ),
      ),
    );
  }
}

/// 허수아비 요약 (Dashboard용)
class HeobySummary extends ConsumerWidget {
  const HeobySummary({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final heobyList = ref.watch(heobyListProvider);

    return heobyList.when(
      data: (heobys) {
        if (heobys.isEmpty) {
          return const Center(child: Text('등록된 허수아비가 없습니다'));
        }

        // 내 허수아비만 표시 (최대 6개)
        final myheobys = heobys.where((s) => s.isOwner).take(6).toList();

        return Container(
          width: double.infinity,
          padding: const EdgeInsets.symmetric(vertical: 12),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: myheobys
                .map(
                  (heoby) => Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(heoby.name, style: const TextStyle(fontWeight: FontWeight.w600)),
                      const SizedBox(height: 4),
                      Text(
                        heoby.status,
                        //   style: TextStyle(color: heoby.isActive ? Colors.green : Colors.red, fontSize: 12),
                      ),
                    ],
                  ),
                )
                .toList(growable: false),
          ),
        );
      },
      loading: () => const Center(child: CircularProgressIndicator()),
      error: (err, stack) => const Center(child: Text('불러오기 실패')),
    );
  }
}
