import 'package:heoby_mobile/features/weather/data/models/weather_model.dart';

import '../../domain/entities/weather_entity.dart';
import '../../domain/repositories/weather_repository.dart';
import '../datasources/weather_remote_data_source.dart';

class WeatherRepositoryImpl implements WeatherRepository {
  final WeatherRemoteDataSource _remote;
  WeatherRepositoryImpl(this._remote);

  @override
  Future<WeatherEntity> getForecast(String crowId) async {
    final models = await _remote.fetchTodayForecast(crowId);
    return models.toEntity();
  }
}
