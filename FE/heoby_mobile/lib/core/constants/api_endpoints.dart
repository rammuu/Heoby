/// Swagger API 엔드포인트 정의
class ApiEndpoints {
  ApiEndpoints._();

  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://k13e106.p.ssafy.io/dev/api',
  );

  /// 연결 타임아웃 (밀리초)
  static const int connectTimeout = 30000;

  /// 응답 타임아웃 (밀리초)
  static const int receiveTimeout = 30000;
}

/// Auth
class AuthApi {
  AuthApi._();

  /// POST /auth/login
  static const String login = '/auth/login';

  /// POST /auth/signup
  static const String signup = '/auth/signup';

  /// POST /auth/refresh
  static const String refresh = '/auth/refresh';

  /// POST /auth/logout
  static const String logout = '/auth/logout';
}

/// Dashboard Controller
class DashboardApi {
  DashboardApi._();

  /// GET /dashboard/scarecrows
  static const String scarecrows = '/dashboard/scarecrows';

  /// GET /dashboard/alarms
  static const String alarms = '/dashboard/alarms';

  /// GET /dashboard/workers
  static const String workers = '/dashboard/workers';

  /// GET /dashboard/map/{crowId}
  static String mapLocation(String crowId) => '/dashboard/map/$crowId';

  /// GET /dashboard/map/detail/{crowId}
  static String mapDetail(String crowId) => '/dashboard/map/detail/$crowId';

  /// GET /dashboard/weather/{crowId}
  static String weather(String crowId) => '/dashboard/weather/$crowId';
}

/// User Controller
class UserApi {
  UserApi._();

  /// GET /users/me
  static const String me = '/users/me';
}

/// Notification Controller
class NotificationApi {
  NotificationApi._();

  /// POST /notifications/blood-pressure
  static const String bloodPressureAlert = '/notifications/blood-pressure';
}

/// Health Check
/// 서버 상태 확인용 API
class HealthApi {
  HealthApi._();

  /// GET /health
  static const String check = '/health';
}
