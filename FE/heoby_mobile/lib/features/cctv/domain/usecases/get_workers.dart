import '../entities/workers_entity.dart';
import '../repositories/cctv_repository.dart';

class GetWorkers {
  final CctvRepository _repo;
  GetWorkers(this._repo);

  Future<WorkersEntity> call() {
    return _repo.getWorkers();
  }
}
