import 'package:dio/dio.dart';
import 'package:heoby_mobile/core/network/dio_client.dart';
import 'package:heoby_mobile/features/weather/data/models/weather_model.dart';

class WeatherRemoteDataSource {
  final DioClient _client;
  WeatherRemoteDataSource(this._client);

  Future<List<WeatherModel>> fetchTodayForecast({String location = 'seoul'}) async {
    final Response response = await _client.get('/weather/forecast/today', queryParameters: {'location': location});

    final data = response.data;

    if (data is List) {
      return data.whereType<Map<String, dynamic>>().map(WeatherModel.fromJson).toList(growable: false);
    }

    if (data is Map && data['items'] is List) {
      return (data['items'] as List)
          .whereType<Map<String, dynamic>>()
          .map(WeatherModel.fromJson)
          .toList(growable: false);
    }

    return const <WeatherModel>[];
  }
}
