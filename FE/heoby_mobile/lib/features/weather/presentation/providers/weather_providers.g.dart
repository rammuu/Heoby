// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'weather_providers.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

String _$weatherRemoteDataSourceHash() =>
    r'2dc3ef6e64e5e9b83b1b71823d3a0b1bc74061de';

/// See also [weatherRemoteDataSource].
@ProviderFor(weatherRemoteDataSource)
final weatherRemoteDataSourceProvider =
    AutoDisposeProvider<WeatherRemoteDataSource>.internal(
      weatherRemoteDataSource,
      name: r'weatherRemoteDataSourceProvider',
      debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
          ? null
          : _$weatherRemoteDataSourceHash,
      dependencies: null,
      allTransitiveDependencies: null,
    );

@Deprecated('Will be removed in 3.0. Use Ref instead')
// ignore: unused_element
typedef WeatherRemoteDataSourceRef =
    AutoDisposeProviderRef<WeatherRemoteDataSource>;
String _$weatherRepositoryHash() => r'89ec69bce886530541cfec1eebf2110b462a3a1b';

/// See also [weatherRepository].
@ProviderFor(weatherRepository)
final weatherRepositoryProvider =
    AutoDisposeProvider<WeatherRepository>.internal(
      weatherRepository,
      name: r'weatherRepositoryProvider',
      debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
          ? null
          : _$weatherRepositoryHash,
      dependencies: null,
      allTransitiveDependencies: null,
    );

@Deprecated('Will be removed in 3.0. Use Ref instead')
// ignore: unused_element
typedef WeatherRepositoryRef = AutoDisposeProviderRef<WeatherRepository>;
String _$getTodayForecastHash() => r'e0ba7af18ee7099d4804a65abac6c413f0249de1';

/// See also [getTodayForecast].
@ProviderFor(getTodayForecast)
final getTodayForecastProvider = AutoDisposeProvider<GetTodayForecast>.internal(
  getTodayForecast,
  name: r'getTodayForecastProvider',
  debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
      ? null
      : _$getTodayForecastHash,
  dependencies: null,
  allTransitiveDependencies: null,
);

@Deprecated('Will be removed in 3.0. Use Ref instead')
// ignore: unused_element
typedef GetTodayForecastRef = AutoDisposeProviderRef<GetTodayForecast>;
String _$todayForecastHash() => r'9ec837999baa46e785cb778af3b7ad40cf1a9942';

/// Copied from Dart SDK
class _SystemHash {
  _SystemHash._();

  static int combine(int hash, int value) {
    // ignore: parameter_assignments
    hash = 0x1fffffff & (hash + value);
    // ignore: parameter_assignments
    hash = 0x1fffffff & (hash + ((0x0007ffff & hash) << 10));
    return hash ^ (hash >> 6);
  }

  static int finish(int hash) {
    // ignore: parameter_assignments
    hash = 0x1fffffff & (hash + ((0x03ffffff & hash) << 3));
    // ignore: parameter_assignments
    hash = hash ^ (hash >> 11);
    return 0x1fffffff & (hash + ((0x00003fff & hash) << 15));
  }
}

/// See also [todayForecast].
@ProviderFor(todayForecast)
const todayForecastProvider = TodayForecastFamily();

/// See also [todayForecast].
class TodayForecastFamily extends Family<AsyncValue<List<WeatherEntity>>> {
  /// See also [todayForecast].
  const TodayForecastFamily();

  /// See also [todayForecast].
  TodayForecastProvider call({String location = 'seoul'}) {
    return TodayForecastProvider(location: location);
  }

  @override
  TodayForecastProvider getProviderOverride(
    covariant TodayForecastProvider provider,
  ) {
    return call(location: provider.location);
  }

  static const Iterable<ProviderOrFamily>? _dependencies = null;

  @override
  Iterable<ProviderOrFamily>? get dependencies => _dependencies;

  static const Iterable<ProviderOrFamily>? _allTransitiveDependencies = null;

  @override
  Iterable<ProviderOrFamily>? get allTransitiveDependencies =>
      _allTransitiveDependencies;

  @override
  String? get name => r'todayForecastProvider';
}

/// See also [todayForecast].
class TodayForecastProvider
    extends AutoDisposeFutureProvider<List<WeatherEntity>> {
  /// See also [todayForecast].
  TodayForecastProvider({String location = 'seoul'})
    : this._internal(
        (ref) => todayForecast(ref as TodayForecastRef, location: location),
        from: todayForecastProvider,
        name: r'todayForecastProvider',
        debugGetCreateSourceHash: const bool.fromEnvironment('dart.vm.product')
            ? null
            : _$todayForecastHash,
        dependencies: TodayForecastFamily._dependencies,
        allTransitiveDependencies:
            TodayForecastFamily._allTransitiveDependencies,
        location: location,
      );

  TodayForecastProvider._internal(
    super._createNotifier, {
    required super.name,
    required super.dependencies,
    required super.allTransitiveDependencies,
    required super.debugGetCreateSourceHash,
    required super.from,
    required this.location,
  }) : super.internal();

  final String location;

  @override
  Override overrideWith(
    FutureOr<List<WeatherEntity>> Function(TodayForecastRef provider) create,
  ) {
    return ProviderOverride(
      origin: this,
      override: TodayForecastProvider._internal(
        (ref) => create(ref as TodayForecastRef),
        from: from,
        name: null,
        dependencies: null,
        allTransitiveDependencies: null,
        debugGetCreateSourceHash: null,
        location: location,
      ),
    );
  }

  @override
  AutoDisposeFutureProviderElement<List<WeatherEntity>> createElement() {
    return _TodayForecastProviderElement(this);
  }

  @override
  bool operator ==(Object other) {
    return other is TodayForecastProvider && other.location == location;
  }

  @override
  int get hashCode {
    var hash = _SystemHash.combine(0, runtimeType.hashCode);
    hash = _SystemHash.combine(hash, location.hashCode);

    return _SystemHash.finish(hash);
  }
}

@Deprecated('Will be removed in 3.0. Use Ref instead')
// ignore: unused_element
mixin TodayForecastRef on AutoDisposeFutureProviderRef<List<WeatherEntity>> {
  /// The parameter `location` of this provider.
  String get location;
}

class _TodayForecastProviderElement
    extends AutoDisposeFutureProviderElement<List<WeatherEntity>>
    with TodayForecastRef {
  _TodayForecastProviderElement(super.provider);

  @override
  String get location => (origin as TodayForecastProvider).location;
}

// ignore_for_file: type=lint
// ignore_for_file: subtype_of_sealed_class, invalid_use_of_internal_member, invalid_use_of_visible_for_testing_member, deprecated_member_use_from_same_package
