import 'package:heoby_mobile/features/heoby/domain/entities/heoby_entity.dart';

abstract class HeobyRepository {
  Future<List<HeobyEntity>> getHeobyList();
}
