import 'package:freezed_annotation/freezed_annotation.dart';

import '../../domain/entities/weather_entity.dart';

part 'weather_model.freezed.dart';
part 'weather_model.g.dart';

@freezed
class WeatherModel with _$WeatherModel {
  const factory WeatherModel({
    required String time,
    required double temperature,
    required double humidity,
    required int precipitationProbability,
    required double windSpeed,
    required String condition,
  }) = _WeatherModel;

  factory WeatherModel.fromJson(Map<String, dynamic> json) =>
      _$WeatherModelFromJson(json);
}

extension WeatherModelX on WeatherModel {
  WeatherEntity toEntity() => WeatherEntity(
        time: time,
        temperature: temperature,
        humidity: humidity,
        precipitationProbability: precipitationProbability,
        windSpeed: windSpeed,
        condition: condition,
      );
}
