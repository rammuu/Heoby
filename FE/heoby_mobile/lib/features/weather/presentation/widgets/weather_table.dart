import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/weather/presentation/providers/weather_providers.dart';
import 'package:heoby_mobile/shared/widgets/box/table_box.dart';

class WeatherTable extends StatelessWidget {
  const WeatherTable({super.key});

  @override
  Widget build(BuildContext context) {
    return TableBox(title: '날씨 예보', header: WeatherHeader(), child: WeatherSummary());
  }
}

class WeatherHeader extends StatelessWidget {
  const WeatherHeader({super.key});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      decoration: BoxDecoration(color: Color(0xffF7F4ED)),
      padding: EdgeInsets.symmetric(vertical: 12),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [Text('08시'), Text('10시'), Text('12시'), Text('14시'), Text('16시'), Text('18시')],
      ),
    );
  }
}

class WeatherSummary extends ConsumerWidget {
  const WeatherSummary({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final asyncData = ref.watch(todayForecastProvider());

    return asyncData.when(
      data: (items) {
        if (items.isEmpty) {
          return _EmptyRow(message: '예보 데이터가 없어요');
        }
        // 상위 6개만 표시
        final top = items.take(6).toList();
        return Container(
          width: double.infinity,
          padding: const EdgeInsets.symmetric(vertical: 12),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: top
                .map((e) => Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(e.time, style: const TextStyle(fontWeight: FontWeight.w600)),
                        const SizedBox(height: 4),
                        Text('${e.temperature.toStringAsFixed(1)}℃'),
                      ],
                    ))
                .toList(growable: false),
          ),
        );
      },
      loading: () => const _LoadingRow(),
      error: (err, stack) => _EmptyRow(message: '불러오기 실패'),
    );
  }
}

class _LoadingRow extends StatelessWidget {
  const _LoadingRow();
  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(vertical: 20),
      alignment: Alignment.center,
      child: const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2)),
    );
  }
}

class _EmptyRow extends StatelessWidget {
  final String message;
  const _EmptyRow({required this.message});
  @override
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(vertical: 16),
      alignment: Alignment.center,
      child: Text(message, style: const TextStyle(color: Colors.grey)),
    );
  }
}
