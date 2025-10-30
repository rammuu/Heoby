// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'weather_entity.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
  'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models',
);

WeatherEntity _$WeatherEntityFromJson(Map<String, dynamic> json) {
  return _WeatherEntity.fromJson(json);
}

/// @nodoc
mixin _$WeatherEntity {
  String get time => throw _privateConstructorUsedError;
  double get temperature => throw _privateConstructorUsedError;
  double get humidity => throw _privateConstructorUsedError;
  int get precipitationProbability => throw _privateConstructorUsedError;
  double get windSpeed => throw _privateConstructorUsedError;
  String get condition => throw _privateConstructorUsedError;

  /// Serializes this WeatherEntity to a JSON map.
  Map<String, dynamic> toJson() => throw _privateConstructorUsedError;

  /// Create a copy of WeatherEntity
  /// with the given fields replaced by the non-null parameter values.
  @JsonKey(includeFromJson: false, includeToJson: false)
  $WeatherEntityCopyWith<WeatherEntity> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $WeatherEntityCopyWith<$Res> {
  factory $WeatherEntityCopyWith(
    WeatherEntity value,
    $Res Function(WeatherEntity) then,
  ) = _$WeatherEntityCopyWithImpl<$Res, WeatherEntity>;
  @useResult
  $Res call({
    String time,
    double temperature,
    double humidity,
    int precipitationProbability,
    double windSpeed,
    String condition,
  });
}

/// @nodoc
class _$WeatherEntityCopyWithImpl<$Res, $Val extends WeatherEntity>
    implements $WeatherEntityCopyWith<$Res> {
  _$WeatherEntityCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  /// Create a copy of WeatherEntity
  /// with the given fields replaced by the non-null parameter values.
  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? time = null,
    Object? temperature = null,
    Object? humidity = null,
    Object? precipitationProbability = null,
    Object? windSpeed = null,
    Object? condition = null,
  }) {
    return _then(
      _value.copyWith(
            time: null == time
                ? _value.time
                : time // ignore: cast_nullable_to_non_nullable
                      as String,
            temperature: null == temperature
                ? _value.temperature
                : temperature // ignore: cast_nullable_to_non_nullable
                      as double,
            humidity: null == humidity
                ? _value.humidity
                : humidity // ignore: cast_nullable_to_non_nullable
                      as double,
            precipitationProbability: null == precipitationProbability
                ? _value.precipitationProbability
                : precipitationProbability // ignore: cast_nullable_to_non_nullable
                      as int,
            windSpeed: null == windSpeed
                ? _value.windSpeed
                : windSpeed // ignore: cast_nullable_to_non_nullable
                      as double,
            condition: null == condition
                ? _value.condition
                : condition // ignore: cast_nullable_to_non_nullable
                      as String,
          )
          as $Val,
    );
  }
}

/// @nodoc
abstract class _$$WeatherEntityImplCopyWith<$Res>
    implements $WeatherEntityCopyWith<$Res> {
  factory _$$WeatherEntityImplCopyWith(
    _$WeatherEntityImpl value,
    $Res Function(_$WeatherEntityImpl) then,
  ) = __$$WeatherEntityImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call({
    String time,
    double temperature,
    double humidity,
    int precipitationProbability,
    double windSpeed,
    String condition,
  });
}

/// @nodoc
class __$$WeatherEntityImplCopyWithImpl<$Res>
    extends _$WeatherEntityCopyWithImpl<$Res, _$WeatherEntityImpl>
    implements _$$WeatherEntityImplCopyWith<$Res> {
  __$$WeatherEntityImplCopyWithImpl(
    _$WeatherEntityImpl _value,
    $Res Function(_$WeatherEntityImpl) _then,
  ) : super(_value, _then);

  /// Create a copy of WeatherEntity
  /// with the given fields replaced by the non-null parameter values.
  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? time = null,
    Object? temperature = null,
    Object? humidity = null,
    Object? precipitationProbability = null,
    Object? windSpeed = null,
    Object? condition = null,
  }) {
    return _then(
      _$WeatherEntityImpl(
        time: null == time
            ? _value.time
            : time // ignore: cast_nullable_to_non_nullable
                  as String,
        temperature: null == temperature
            ? _value.temperature
            : temperature // ignore: cast_nullable_to_non_nullable
                  as double,
        humidity: null == humidity
            ? _value.humidity
            : humidity // ignore: cast_nullable_to_non_nullable
                  as double,
        precipitationProbability: null == precipitationProbability
            ? _value.precipitationProbability
            : precipitationProbability // ignore: cast_nullable_to_non_nullable
                  as int,
        windSpeed: null == windSpeed
            ? _value.windSpeed
            : windSpeed // ignore: cast_nullable_to_non_nullable
                  as double,
        condition: null == condition
            ? _value.condition
            : condition // ignore: cast_nullable_to_non_nullable
                  as String,
      ),
    );
  }
}

/// @nodoc
@JsonSerializable()
class _$WeatherEntityImpl implements _WeatherEntity {
  const _$WeatherEntityImpl({
    required this.time,
    required this.temperature,
    required this.humidity,
    required this.precipitationProbability,
    required this.windSpeed,
    required this.condition,
  });

  factory _$WeatherEntityImpl.fromJson(Map<String, dynamic> json) =>
      _$$WeatherEntityImplFromJson(json);

  @override
  final String time;
  @override
  final double temperature;
  @override
  final double humidity;
  @override
  final int precipitationProbability;
  @override
  final double windSpeed;
  @override
  final String condition;

  @override
  String toString() {
    return 'WeatherEntity(time: $time, temperature: $temperature, humidity: $humidity, precipitationProbability: $precipitationProbability, windSpeed: $windSpeed, condition: $condition)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$WeatherEntityImpl &&
            (identical(other.time, time) || other.time == time) &&
            (identical(other.temperature, temperature) ||
                other.temperature == temperature) &&
            (identical(other.humidity, humidity) ||
                other.humidity == humidity) &&
            (identical(
                  other.precipitationProbability,
                  precipitationProbability,
                ) ||
                other.precipitationProbability == precipitationProbability) &&
            (identical(other.windSpeed, windSpeed) ||
                other.windSpeed == windSpeed) &&
            (identical(other.condition, condition) ||
                other.condition == condition));
  }

  @JsonKey(includeFromJson: false, includeToJson: false)
  @override
  int get hashCode => Object.hash(
    runtimeType,
    time,
    temperature,
    humidity,
    precipitationProbability,
    windSpeed,
    condition,
  );

  /// Create a copy of WeatherEntity
  /// with the given fields replaced by the non-null parameter values.
  @JsonKey(includeFromJson: false, includeToJson: false)
  @override
  @pragma('vm:prefer-inline')
  _$$WeatherEntityImplCopyWith<_$WeatherEntityImpl> get copyWith =>
      __$$WeatherEntityImplCopyWithImpl<_$WeatherEntityImpl>(this, _$identity);

  @override
  Map<String, dynamic> toJson() {
    return _$$WeatherEntityImplToJson(this);
  }
}

abstract class _WeatherEntity implements WeatherEntity {
  const factory _WeatherEntity({
    required final String time,
    required final double temperature,
    required final double humidity,
    required final int precipitationProbability,
    required final double windSpeed,
    required final String condition,
  }) = _$WeatherEntityImpl;

  factory _WeatherEntity.fromJson(Map<String, dynamic> json) =
      _$WeatherEntityImpl.fromJson;

  @override
  String get time;
  @override
  double get temperature;
  @override
  double get humidity;
  @override
  int get precipitationProbability;
  @override
  double get windSpeed;
  @override
  String get condition;

  /// Create a copy of WeatherEntity
  /// with the given fields replaced by the non-null parameter values.
  @override
  @JsonKey(includeFromJson: false, includeToJson: false)
  _$$WeatherEntityImplCopyWith<_$WeatherEntityImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
