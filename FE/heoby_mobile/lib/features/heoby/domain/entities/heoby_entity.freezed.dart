// coverage:ignore-file
// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'heoby_entity.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

T _$identity<T>(T value) => value;

final _privateConstructorUsedError = UnsupportedError(
  'It seems like you constructed your class using `MyClass._()`. This constructor is only meant to be used by freezed and you are not supposed to need it nor use it.\nPlease check the documentation here for more information: https://github.com/rrousselGit/freezed#adding-getters-and-methods-to-our-models',
);

/// @nodoc
mixin _$HeobyEntity {
  String get id => throw _privateConstructorUsedError;
  String get name => throw _privateConstructorUsedError;
  Location get location => throw _privateConstructorUsedError;
  String get ownerName => throw _privateConstructorUsedError;
  String get status => throw _privateConstructorUsedError;
  String get updatedAt => throw _privateConstructorUsedError;
  bool get isOwner => throw _privateConstructorUsedError;
  String get serialNumber => throw _privateConstructorUsedError;

  /// Create a copy of HeobyEntity
  /// with the given fields replaced by the non-null parameter values.
  @JsonKey(includeFromJson: false, includeToJson: false)
  $HeobyEntityCopyWith<HeobyEntity> get copyWith =>
      throw _privateConstructorUsedError;
}

/// @nodoc
abstract class $HeobyEntityCopyWith<$Res> {
  factory $HeobyEntityCopyWith(
    HeobyEntity value,
    $Res Function(HeobyEntity) then,
  ) = _$HeobyEntityCopyWithImpl<$Res, HeobyEntity>;
  @useResult
  $Res call({
    String id,
    String name,
    Location location,
    String ownerName,
    String status,
    String updatedAt,
    bool isOwner,
    String serialNumber,
  });

  $LocationCopyWith<$Res> get location;
}

/// @nodoc
class _$HeobyEntityCopyWithImpl<$Res, $Val extends HeobyEntity>
    implements $HeobyEntityCopyWith<$Res> {
  _$HeobyEntityCopyWithImpl(this._value, this._then);

  // ignore: unused_field
  final $Val _value;
  // ignore: unused_field
  final $Res Function($Val) _then;

  /// Create a copy of HeobyEntity
  /// with the given fields replaced by the non-null parameter values.
  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? name = null,
    Object? location = null,
    Object? ownerName = null,
    Object? status = null,
    Object? updatedAt = null,
    Object? isOwner = null,
    Object? serialNumber = null,
  }) {
    return _then(
      _value.copyWith(
            id: null == id
                ? _value.id
                : id // ignore: cast_nullable_to_non_nullable
                      as String,
            name: null == name
                ? _value.name
                : name // ignore: cast_nullable_to_non_nullable
                      as String,
            location: null == location
                ? _value.location
                : location // ignore: cast_nullable_to_non_nullable
                      as Location,
            ownerName: null == ownerName
                ? _value.ownerName
                : ownerName // ignore: cast_nullable_to_non_nullable
                      as String,
            status: null == status
                ? _value.status
                : status // ignore: cast_nullable_to_non_nullable
                      as String,
            updatedAt: null == updatedAt
                ? _value.updatedAt
                : updatedAt // ignore: cast_nullable_to_non_nullable
                      as String,
            isOwner: null == isOwner
                ? _value.isOwner
                : isOwner // ignore: cast_nullable_to_non_nullable
                      as bool,
            serialNumber: null == serialNumber
                ? _value.serialNumber
                : serialNumber // ignore: cast_nullable_to_non_nullable
                      as String,
          )
          as $Val,
    );
  }

  /// Create a copy of HeobyEntity
  /// with the given fields replaced by the non-null parameter values.
  @override
  @pragma('vm:prefer-inline')
  $LocationCopyWith<$Res> get location {
    return $LocationCopyWith<$Res>(_value.location, (value) {
      return _then(_value.copyWith(location: value) as $Val);
    });
  }
}

/// @nodoc
abstract class _$$HeobyEntityImplCopyWith<$Res>
    implements $HeobyEntityCopyWith<$Res> {
  factory _$$HeobyEntityImplCopyWith(
    _$HeobyEntityImpl value,
    $Res Function(_$HeobyEntityImpl) then,
  ) = __$$HeobyEntityImplCopyWithImpl<$Res>;
  @override
  @useResult
  $Res call({
    String id,
    String name,
    Location location,
    String ownerName,
    String status,
    String updatedAt,
    bool isOwner,
    String serialNumber,
  });

  @override
  $LocationCopyWith<$Res> get location;
}

/// @nodoc
class __$$HeobyEntityImplCopyWithImpl<$Res>
    extends _$HeobyEntityCopyWithImpl<$Res, _$HeobyEntityImpl>
    implements _$$HeobyEntityImplCopyWith<$Res> {
  __$$HeobyEntityImplCopyWithImpl(
    _$HeobyEntityImpl _value,
    $Res Function(_$HeobyEntityImpl) _then,
  ) : super(_value, _then);

  /// Create a copy of HeobyEntity
  /// with the given fields replaced by the non-null parameter values.
  @pragma('vm:prefer-inline')
  @override
  $Res call({
    Object? id = null,
    Object? name = null,
    Object? location = null,
    Object? ownerName = null,
    Object? status = null,
    Object? updatedAt = null,
    Object? isOwner = null,
    Object? serialNumber = null,
  }) {
    return _then(
      _$HeobyEntityImpl(
        id: null == id
            ? _value.id
            : id // ignore: cast_nullable_to_non_nullable
                  as String,
        name: null == name
            ? _value.name
            : name // ignore: cast_nullable_to_non_nullable
                  as String,
        location: null == location
            ? _value.location
            : location // ignore: cast_nullable_to_non_nullable
                  as Location,
        ownerName: null == ownerName
            ? _value.ownerName
            : ownerName // ignore: cast_nullable_to_non_nullable
                  as String,
        status: null == status
            ? _value.status
            : status // ignore: cast_nullable_to_non_nullable
                  as String,
        updatedAt: null == updatedAt
            ? _value.updatedAt
            : updatedAt // ignore: cast_nullable_to_non_nullable
                  as String,
        isOwner: null == isOwner
            ? _value.isOwner
            : isOwner // ignore: cast_nullable_to_non_nullable
                  as bool,
        serialNumber: null == serialNumber
            ? _value.serialNumber
            : serialNumber // ignore: cast_nullable_to_non_nullable
                  as String,
      ),
    );
  }
}

/// @nodoc

class _$HeobyEntityImpl extends _HeobyEntity {
  const _$HeobyEntityImpl({
    required this.id,
    required this.name,
    required this.location,
    required this.ownerName,
    required this.status,
    required this.updatedAt,
    required this.isOwner,
    required this.serialNumber,
  }) : super._();

  @override
  final String id;
  @override
  final String name;
  @override
  final Location location;
  @override
  final String ownerName;
  @override
  final String status;
  @override
  final String updatedAt;
  @override
  final bool isOwner;
  @override
  final String serialNumber;

  @override
  String toString() {
    return 'HeobyEntity(id: $id, name: $name, location: $location, ownerName: $ownerName, status: $status, updatedAt: $updatedAt, isOwner: $isOwner, serialNumber: $serialNumber)';
  }

  @override
  bool operator ==(Object other) {
    return identical(this, other) ||
        (other.runtimeType == runtimeType &&
            other is _$HeobyEntityImpl &&
            (identical(other.id, id) || other.id == id) &&
            (identical(other.name, name) || other.name == name) &&
            (identical(other.location, location) ||
                other.location == location) &&
            (identical(other.ownerName, ownerName) ||
                other.ownerName == ownerName) &&
            (identical(other.status, status) || other.status == status) &&
            (identical(other.updatedAt, updatedAt) ||
                other.updatedAt == updatedAt) &&
            (identical(other.isOwner, isOwner) || other.isOwner == isOwner) &&
            (identical(other.serialNumber, serialNumber) ||
                other.serialNumber == serialNumber));
  }

  @override
  int get hashCode => Object.hash(
    runtimeType,
    id,
    name,
    location,
    ownerName,
    status,
    updatedAt,
    isOwner,
    serialNumber,
  );

  /// Create a copy of HeobyEntity
  /// with the given fields replaced by the non-null parameter values.
  @JsonKey(includeFromJson: false, includeToJson: false)
  @override
  @pragma('vm:prefer-inline')
  _$$HeobyEntityImplCopyWith<_$HeobyEntityImpl> get copyWith =>
      __$$HeobyEntityImplCopyWithImpl<_$HeobyEntityImpl>(this, _$identity);
}

abstract class _HeobyEntity extends HeobyEntity {
  const factory _HeobyEntity({
    required final String id,
    required final String name,
    required final Location location,
    required final String ownerName,
    required final String status,
    required final String updatedAt,
    required final bool isOwner,
    required final String serialNumber,
  }) = _$HeobyEntityImpl;
  const _HeobyEntity._() : super._();

  @override
  String get id;
  @override
  String get name;
  @override
  Location get location;
  @override
  String get ownerName;
  @override
  String get status;
  @override
  String get updatedAt;
  @override
  bool get isOwner;
  @override
  String get serialNumber;

  /// Create a copy of HeobyEntity
  /// with the given fields replaced by the non-null parameter values.
  @override
  @JsonKey(includeFromJson: false, includeToJson: false)
  _$$HeobyEntityImplCopyWith<_$HeobyEntityImpl> get copyWith =>
      throw _privateConstructorUsedError;
}
