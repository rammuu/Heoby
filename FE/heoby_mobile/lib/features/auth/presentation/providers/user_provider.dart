import 'package:heoby_mobile/core/di/injection.dart';
import 'package:heoby_mobile/features/auth/domain/entities/user_entity.dart';
import 'package:heoby_mobile/features/auth/domain/usecases/get_user.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import 'auth_provider.dart';

part 'user_provider.g.dart';

@Riverpod(keepAlive: true)
class User extends _$User {
  GetUser get _getUserInfo => getIt<GetUser>();

  @override
  UserEntity? build() {
    // authProvider의 상태 변화 감시
    ref.listen(authProvider, (previous, next) {
      final prevToken = previous?.data.accessToken;
      final nextToken = next.data.accessToken;

      // 로그인 상태로 변경되면 사용자 정보 자동 로드
      if (nextToken != null && nextToken.isNotEmpty && prevToken != nextToken) {
        fetchUserInfo();
      }
      // 로그아웃 상태로 변경되면 사용자 정보 삭제
      else if ((nextToken == null || nextToken.isEmpty) && prevToken != nextToken) {
        clearUser();
      }
    });

    // 초기 빌드 시 이미 로그인되어 있으면 사용자 정보 로드
    final currentAuth = ref.read(authProvider);
    final currentToken = currentAuth.data.accessToken;
    if (currentToken != null && currentToken.isNotEmpty) {
      Future.microtask(() => fetchUserInfo());
    }

    return null;
  }

  Future<void> fetchUserInfo() async {
    try {
      final user = await _getUserInfo();
      state = user;
    } catch (e) {
      // 오류 처리
      state = null;
    }
  }

  void clearUser() => state = null;

  /// 사용자 역할 확인 (helper)
  bool get isAdmin => state?.role == UserRole.admin;
  bool get isLeader => state?.role == UserRole.leader;
  bool get isUser => state?.role == UserRole.user;
}
