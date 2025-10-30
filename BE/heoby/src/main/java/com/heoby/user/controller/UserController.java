package com.heoby.user.controller;

import com.heoby.global.common.entity.User;
import com.heoby.user.repository.UserRepository;
import java.util.Map;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
public class UserController {
    private final UserRepository userRepository;

    @GetMapping("/users/me")
    public ResponseEntity<?> me(Authentication auth) {
        User u = userRepository.findById(auth.getName()).orElseThrow();
        return ResponseEntity.ok(Map.of(
            "userUuid", u.getUserUuid(),
            "email", u.getEmail(),
            "username", u.getUsername(),
            "role", u.getRole().name()
        ));
    }

}
