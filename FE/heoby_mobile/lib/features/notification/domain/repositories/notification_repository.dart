import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';

abstract class NotificationRepository {
  Future<NotificationEntity> getNotification();
}
