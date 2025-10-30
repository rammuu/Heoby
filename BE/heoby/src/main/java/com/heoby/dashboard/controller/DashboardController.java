package com.heoby.dashboard.controller;

import com.heoby.alert.dto.AlarmListResponse;
import com.heoby.dashboard.dto.MapDetailResponse;
import com.heoby.dashboard.dto.MapResponse;
import com.heoby.dashboard.dto.ScarecrowListResponse;
import com.heoby.dashboard.dto.WorkerResponse;
import com.heoby.dashboard.service.DashboardService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/dashboard")
@RequiredArgsConstructor
public class DashboardController {

    private final DashboardService dashboardService;

    @GetMapping("/workers")
    public ResponseEntity<WorkerResponse> getWorkerCount(Authentication auth) {
        String userUuid = auth.getName();
        return ResponseEntity.ok(dashboardService.getWorkerCount(userUuid));
    }

    @GetMapping("/scarecrows")
    public ResponseEntity<ScarecrowListResponse> getScarecrowLists(Authentication auth) {
        String userUuid = auth.getName();
        return ResponseEntity.ok(dashboardService.getScarecrows(userUuid));
    }

    @GetMapping("/map/{crowId}")
    public ResponseEntity<MapResponse> getMap(@PathVariable String crowId, Authentication auth) {
        String userUuid = auth.getName();
        return ResponseEntity.ok(dashboardService.getMap(crowId, userUuid));
    }

    @GetMapping("/map/detail/{crowId}")
    public ResponseEntity<MapDetailResponse> getMapDetail(@PathVariable String crowId, Authentication auth) {
        String userUuid = auth.getName();
        return ResponseEntity.ok(dashboardService.getMapDetail(crowId, userUuid));
    }

    @GetMapping("/alarms")
    public ResponseEntity<AlarmListResponse> getAlarms(Authentication auth) {
        String userUuid = auth.getName();
        return ResponseEntity.ok(dashboardService.getAlarms(userUuid));
    }
}
