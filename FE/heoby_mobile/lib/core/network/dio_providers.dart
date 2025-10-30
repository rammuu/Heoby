import 'package:riverpod_annotation/riverpod_annotation.dart';

import 'dio_client.dart';

part 'dio_providers.g.dart';

@riverpod
DioClient dioClient(DioClientRef ref) {
  // Simple provider for a shared DioClient instance
  return DioClient();
}

