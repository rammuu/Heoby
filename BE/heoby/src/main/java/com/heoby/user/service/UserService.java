package com.heoby.user.service;

import com.heoby.global.common.entity.User;
import com.heoby.global.common.enums.Role;
import com.heoby.user.repository.UserRepository;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class UserService {
    private final UserRepository userRepository;
    private final PasswordEncoder encoder;

    public User signup(String email, String password, String username) {
        if (userRepository.existsByEmail(email)) {
            throw new IllegalArgumentException("이미 가입된 이메일입니다.");
        }
        User u = User.builder()
            .userUuid(UUID.randomUUID().toString())
            .email(email)
            .password(encoder.encode(password))
            .username(username)
            .role(Role.USER)
            .build();
        return userRepository.save(u);
    }

}
