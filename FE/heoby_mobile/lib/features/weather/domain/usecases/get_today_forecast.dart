import '../entities/weather_entity.dart';
import '../repositories/weather_repository.dart';

class GetForecast {
  final WeatherRepository _repo;
  GetForecast(this._repo);

  Future<WeatherEntity> call(String crowId) {
    return _repo.getForecast(crowId);
  }
}
