package com.heoby.auth.service;

import com.heoby.auth.dto.request.LoginRequest;
import com.heoby.auth.dto.request.RefreshRequest;
import com.heoby.auth.dto.request.SignupRequest;
import com.heoby.auth.dto.response.LoginResponse;
import com.heoby.auth.dto.response.TokenResponse;
import com.heoby.auth.dto.response.UserDto;
import com.heoby.global.common.entity.User;
import com.heoby.global.security.JwtTokenProvider;
import com.heoby.user.repository.UserRepository;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional
public class AuthServiceImpl implements AuthService{
    private final UserRepository users;
    private final PasswordEncoder encoder;
    private final JwtTokenProvider jwt;
    private final StringRedisTemplate redis;

    private static final String RT = "auth:rt:";     // refresh 저장
    private static final String USED = "auth:rt:used:"; // 재사용 탐지

    @Override
    public void signup(SignupRequest req) {
        if (users.existsByEmail(req.email())) {
            throw new IllegalArgumentException("이미 가입된 이메일입니다.");
        }

        User u = User.builder()
            .userUuid(UUID.randomUUID().toString())
            .email(req.email())
            .password(encoder.encode(req.password()))
            .username(req.username())
            .role(req.role())
            .userVillageId(req.villageId()) // 그대로 세팅 (null 가능)
            .build();
        users.save(u);
    }

    @Override
    public LoginResponse login(LoginRequest req) {
        User u = users.findByEmail(req.email())
            .orElseThrow(() -> new IllegalArgumentException("존재하지 않는 이메일입니다."));
        if (!encoder.matches(req.password(), u.getPassword())) {
            throw new IllegalArgumentException("비밀번호가 올바르지 않습니다.");
        }
        String jti = UUID.randomUUID().toString();
        String access = jwt.createAccess(u.getUserUuid(), u.getRole().name());
        String refresh = jwt.createRefresh(u.getUserUuid(), jti);
        // Redis 저장 (유효성 검증용)
        redis.opsForValue().set(RT + jti, u.getUserUuid(), jwt.refreshTtl(), TimeUnit.SECONDS);

        return new LoginResponse(access, jwt.accessTtl(), refresh, jwt.refreshTtl(), UserDto.from(u));
    }

    @Override
    public TokenResponse refresh(RefreshRequest req) {
        var claims = jwt.parse(req.refreshToken());
        String userUuid = claims.getSubject();
        String jti = claims.getId();

        // 재사용 탐지
        Boolean first = redis.opsForValue().setIfAbsent(USED + jti, "1", 30, TimeUnit.DAYS);
        if (Boolean.FALSE.equals(first)) throw new IllegalStateException("REFRESH_REUSED_DETECTED");

        // 유효성 확인
        String v = redis.opsForValue().get(RT + jti);
        if (v == null || !v.equals(userUuid)) throw new IllegalStateException("REFRESH_REVOKED_OR_EXPIRED");

        // 로테이션
        redis.delete(RT + jti);
        String newJti = UUID.randomUUID().toString();
        String access = jwt.createAccess(userUuid,
            users.findById(userUuid).orElseThrow().getRole().name());
        String refresh = jwt.createRefresh(userUuid, newJti);
        redis.opsForValue().set(RT + newJti, userUuid, jwt.refreshTtl(), TimeUnit.SECONDS);

        return new TokenResponse(access, jwt.accessTtl(), refresh, jwt.refreshTtl(), userUuid);
    }

    @Override
    public void logout(RefreshRequest req) {
        var claims = jwt.parse(req.refreshToken());
        String jti = claims.getId();
        redis.delete(RT + jti);
        redis.opsForValue().set(USED + jti, "1", 30, TimeUnit.DAYS);
    }

}
