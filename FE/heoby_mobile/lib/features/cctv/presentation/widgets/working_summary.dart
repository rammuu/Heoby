import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/cctv/presentation/providers/cctv_provider.dart';
import 'package:heoby_mobile/shared/widgets/box/base_box.dart';

class WorkingSummary extends ConsumerWidget {
  const WorkingSummary({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final cctvState = ref.watch(cctvProvider);
    final workers = cctvState.data?.workers ?? 0;

    return BaseBox(
      title: '작업 중',
      child: _WorkingSummaryValue(value: workers),
    );
  }
}

Widget _WorkingSummaryValue({required int value}) {
  return Text('$value 명', style: const TextStyle(fontSize: 36));
}
