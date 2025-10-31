package com.heoby.user.service;

import com.heoby.global.common.entity.User;
import com.heoby.global.common.enums.Role;
import com.heoby.global.exception.CustomException;
import com.heoby.user.dto.request.UserUpdateRequest;
import com.heoby.user.dto.response.UserResponse;
import com.heoby.user.repository.UserRepository;
import java.util.UUID;

import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
@RequiredArgsConstructor
@Transactional
public class UserServiceImpl implements UserService{
    private final UserRepository userRepository;

    @Override
    public UserResponse getMe(String userUuid) {
        User user = userRepository.findById(userUuid)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "회원 정보를 찾을 수 없습니다."));

        return UserResponse.builder()
                .userUuid(user.getUserUuid())
                .userVillageId(user.getUserVillageId())
                .username(user.getUsername())
                .email(user.getEmail())
                .role(user.getRole())
                .build();
    }


    @Override
    public void updateUser(String userUuid, UserUpdateRequest req) {
        User user = userRepository.findById(userUuid)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "회원 정보를 찾을 수 없습니다."));

        // 변경 필드만 반영
        if (req.getUserVillageId() != null) {
            user.setUserVillageId(req.getUserVillageId());
        }
        if (req.getUsername() != null && !req.getUsername().isBlank()) {
            user.setUsername(req.getUsername());
        }

        userRepository.save(user);
    }


}
