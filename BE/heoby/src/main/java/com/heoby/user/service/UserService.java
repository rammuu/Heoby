package com.heoby.user.service;

import com.heoby.user.dto.response.UserResponse;

public interface UserService {

    UserResponse getMe(String userUuid);
    void updateUser(String userUuid, com.heoby.user.dto.request.UserUpdateRequest req);
}
