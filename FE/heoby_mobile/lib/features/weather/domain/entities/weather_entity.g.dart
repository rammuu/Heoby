// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'weather_entity.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_$WeatherEntityImpl _$$WeatherEntityImplFromJson(Map<String, dynamic> json) =>
    _$WeatherEntityImpl(
      time: json['time'] as String,
      temperature: (json['temperature'] as num).toDouble(),
      humidity: (json['humidity'] as num).toDouble(),
      precipitationProbability: (json['precipitationProbability'] as num)
          .toInt(),
      windSpeed: (json['windSpeed'] as num).toDouble(),
      condition: json['condition'] as String,
    );

Map<String, dynamic> _$$WeatherEntityImplToJson(_$WeatherEntityImpl instance) =>
    <String, dynamic>{
      'time': instance.time,
      'temperature': instance.temperature,
      'humidity': instance.humidity,
      'precipitationProbability': instance.precipitationProbability,
      'windSpeed': instance.windSpeed,
      'condition': instance.condition,
    };
