import 'package:freezed_annotation/freezed_annotation.dart';

import '../../../../core/models/location.dart';

part 'heoby_entity.freezed.dart';
// part 'heoby_entity.g.dart';

@freezed
class HeobyEntity with _$HeobyEntity {
  const HeobyEntity._();

  const factory HeobyEntity({
    required String id,
    required String name,
    required Location location,
    required String ownerName,
    required String status,
    required String updatedAt,
    required bool isOwner,
    required String serialNumber,
  }) = _HeobyEntity;
}
