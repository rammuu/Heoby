import 'package:dio/dio.dart';
import 'package:heoby_mobile/core/constants/api_endpoints.dart';
import 'package:heoby_mobile/core/network/dio_client.dart';
import 'package:heoby_mobile/features/notification/data/models/notification_model.dart';

class NotificationRemoteDataSource {
  final DioClient _client;
  NotificationRemoteDataSource(this._client);

  /// GET /dashboard/alarms
  Future<NotificationModel> getNotification() async {
    final Response response = await _client.get(DashboardApi.alarms);

    final data = response.data;

    if (data is Map<String, dynamic>) {
      return NotificationModel.fromJson(data);
    }

    throw Exception('Invalid response format');
  }
}
