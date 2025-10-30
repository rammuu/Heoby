import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../../../core/network/dio_providers.dart';
import '../../data/datasources/weather_remote_data_source.dart';
import '../../data/repositories/weather_repository_impl.dart';
import '../../domain/entities/weather_entity.dart';
import '../../domain/repositories/weather_repository.dart';
import '../../domain/usecases/get_today_forecast.dart';

part 'weather_providers.g.dart';

@riverpod
WeatherRemoteDataSource weatherRemoteDataSource(WeatherRemoteDataSourceRef ref) {
  final client = ref.watch(dioClientProvider);
  return WeatherRemoteDataSource(client);
}

@riverpod
WeatherRepository weatherRepository(WeatherRepositoryRef ref) {
  final remote = ref.watch(weatherRemoteDataSourceProvider);
  return WeatherRepositoryImpl(remote);
}

@riverpod
GetTodayForecast getTodayForecast(GetTodayForecastRef ref) {
  final repo = ref.watch(weatherRepositoryProvider);
  return GetTodayForecast(repo);
}

@riverpod
Future<List<WeatherEntity>> todayForecast(TodayForecastRef ref, {String location = 'seoul'}) async {
  final usecase = ref.watch(getTodayForecastProvider);
  return usecase(location: location);
}

