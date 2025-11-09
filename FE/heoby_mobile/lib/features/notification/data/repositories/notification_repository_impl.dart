import 'package:heoby_mobile/features/notification/data/datasources/notification_remote_data_source.dart';
import 'package:heoby_mobile/features/notification/data/models/notification_model.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:heoby_mobile/features/notification/domain/repositories/notification_repository.dart';

class NotificationRepositoryImpl implements NotificationRepository {
  final NotificationRemoteDataSource _remote;

  NotificationRepositoryImpl(this._remote);

  @override
  Future<NotificationEntity> getNotification() async {
    final NotificationModel response = await _remote.getNotification();

    return response.toEntity();
  }
}
