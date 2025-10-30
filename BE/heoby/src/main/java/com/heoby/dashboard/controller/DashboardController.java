package com.heoby.dashboard.controller;

import com.heoby.dashboard.dto.MapDetailResponse;
import com.heoby.dashboard.dto.MapResponse;
import com.heoby.dashboard.dto.ScarecrowListResponse;
import com.heoby.dashboard.dto.WorkerResponse;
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
    public ResponseEntity<WorkerResponse> getWorkerCount(
        @RequestHeader("useruuid") UUID userUuid
    ) {
        WorkerResponse response = dashboardService.getWorkerCount(userUuid);
        return ResponseEntity.ok(response);
    }

    @GetMapping("/scarecrows")
    public ResponseEntity<ScarecrowListResponse> getScarecrowLists(
        @RequestHeader("useruuid") UUID userUuid
    ) {
        return ResponseEntity.ok(dashboardService.getScarecrows(userUuid));
    }

    @GetMapping("/map/{crowId}")
    public ResponseEntity<MapResponse> getMap(
        @PathVariable String crowId,
        @RequestHeader("useruuid") UUID userUuid
    ) {
        return ResponseEntity.ok(dashboardService.getMap(crowId, userUuid));
    }

    @GetMapping("/map/detail/{crowId}")
    public ResponseEntity<MapDetailResponse> getMapDetail(
        @PathVariable String crowId,
        @RequestHeader("useruuid") UUID userUuid
    ) {
        return ResponseEntity.ok(dashboardService.getMapDetail(crowId, userUuid));
    }
}
