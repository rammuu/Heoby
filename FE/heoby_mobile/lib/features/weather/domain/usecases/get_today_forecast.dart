import '../entities/weather_entity.dart';
import '../repositories/weather_repository.dart';

class GetTodayForecast {
  final WeatherRepository _repo;
  GetTodayForecast(this._repo);

  Future<List<WeatherEntity>> call({String location = 'seoul'}) {
    return _repo.getTodayForecast(location: location);
  }
}

