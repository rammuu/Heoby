package com.heoby.dashboard.controller;

import com.heoby.dashboard.dto.DashboardWorkerResponse;
import com.heoby.dashboard.service.DashboardService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.UUID;

@RestController
@RequestMapping("/dashboard")
@RequiredArgsConstructor
public class DashboardController {

    private final DashboardService dashboardService;

    /**
     * 임시: useruuid 헤더 기반으로 허수아비 수(=임시 작업자 수)를 조회
     */
    @GetMapping("/workers")
    public ResponseEntity<DashboardWorkerResponse> getWorkerCount(
        @RequestHeader("useruuid") UUID userUuid
    ) {
        DashboardWorkerResponse response = dashboardService.getWorkerCount(userUuid);
        return ResponseEntity.ok(response);
    }
}
