import 'package:freezed_annotation/freezed_annotation.dart';

part 'weather_entity.freezed.dart';
part 'weather_entity.g.dart';

@freezed
class WeatherEntity with _$WeatherEntity {
  const factory WeatherEntity({
    required String time,
    required double temperature,
    required double humidity,
    required int precipitationProbability,
    required double windSpeed,
    required String condition,
  }) = _WeatherEntity;

  factory WeatherEntity.fromJson(Map<String, dynamic> json) => _$WeatherEntityFromJson(json);
}
