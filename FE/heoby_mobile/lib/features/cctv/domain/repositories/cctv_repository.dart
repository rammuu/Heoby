import 'package:heoby_mobile/features/cctv/domain/entities/workers_entity.dart';

abstract class CctvRepository {
  Future<WorkersEntity> getWorkers();
}
