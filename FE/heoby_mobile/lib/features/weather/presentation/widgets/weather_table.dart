import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:heoby_mobile/features/weather/presentation/providers/weather_providers.dart';
import 'package:heoby_mobile/shared/widgets/box/table_box.dart';

class WeatherTable extends ConsumerWidget {
  const WeatherTable({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final asyncData = ref.watch(todayForecastProvider);

    return asyncData.when(
      data: (weather) {
        if (weather.forecasts.isEmpty) {
          return TableBox(
            title: '날씨 예보',
            header: const [],
            child: _EmptyRow(message: '예보 데이터가 없어요'),
          );
        }

        // 상위 6개만 추출
        final items = weather.forecasts.take(6).toList();

        // 시간 헤더 생성 (HH시 형식)
        final header = items.map((e) => '${int.parse(e.time.substring(11, 13))}시').toList();

        return TableBox(
          title: '날씨 예보',
          header: header,
          child: WeatherSummary(items: items),
        );
      },
      loading: () => TableBox(
        title: '날씨 예보',
        header: const ['', '', '', '', '', ''],
        child: const _LoadingRow(),
      ),
      error: (err, stack) => TableBox(
        title: '날씨 예보',
        header: const [],
        child: _EmptyRow(message: '불러오기 실패'),
      ),
    );
  }
}

class WeatherSummary extends StatelessWidget {
  final List<dynamic> items;

  const WeatherSummary({super.key, required this.items});

  String _getConditionEmoji(String condition) {
    switch (condition.toUpperCase()) {
      case 'SUNNY':
        return '☀️';
      case 'CLOUDY':
        return '☁️';
      case 'RAINY':
        return '🌧️';
      case 'SNOWY':
        return '❄️';
      default:
        return '🌤️';
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
      child: Row(
        children: items.map((e) {
          return Expanded(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  _getConditionEmoji(e.condition),
                  style: const TextStyle(fontSize: 18),
                ),
                const SizedBox(height: 4),
                Text(
                  '${e.temperature.toStringAsFixed(0)}℃',
                  style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w600),
                ),
              ],
            ),
          );
        }).toList(),
      ),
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
