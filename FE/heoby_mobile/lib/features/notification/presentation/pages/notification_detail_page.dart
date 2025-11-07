import 'package:flutter/material.dart';
import 'package:heoby_mobile/features/notification/domain/entities/notification_entity.dart';
import 'package:heoby_mobile/features/notification/presentation/widgets/notification_detail.dart';
import 'package:heoby_mobile/shared/widgets/layout/base_layout.dart';

class NotificationDetailPage extends StatelessWidget {
  const NotificationDetailPage({super.key, required this.alert});

  final NotificationAlertEntity alert;

  @override
  Widget build(BuildContext context) {
    return BaseLayout(
      title: 'Notification Detail',
      children: [
        NotificationDetail(
          alert: alert,
          onMarkAsRead: (uuid) {
            // TODO: Mark as read API call
            Navigator.pop(context);
          },
          onDelete: (uuid) {
            // TODO: Delete API call
            Navigator.pop(context);
          },
        ),
      ],
    );
  }
}
