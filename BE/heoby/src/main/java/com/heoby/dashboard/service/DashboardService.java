package com.heoby.dashboard.service;

import com.heoby.dashboard.dto.MapDetailResponse;
import com.heoby.dashboard.dto.MapDetailResponse.Location;
import com.heoby.dashboard.dto.MapDetailResponse.WildlifeItem;
import com.heoby.dashboard.dto.MapResponse;
import com.heoby.dashboard.dto.ScarecrowListResponse;
import com.heoby.dashboard.dto.ScarecrowListResponse.ScarecrowItem;
import com.heoby.dashboard.dto.WorkerResponse;
import com.heoby.detection.repository.DetectionRepository;
import com.heoby.global.common.entity.Detection;
import com.heoby.global.common.entity.Scarecrow;
import com.heoby.global.common.entity.Sensor;
import com.heoby.global.common.enums.ComponentStatus;
import com.heoby.scarecrow.repository.ScarecrowRepository;
import com.heoby.sensor.repository.SensorRepository;
import java.time.LocalDateTime;
import java.util.Set;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.UUID;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class DashboardService {

  private final ScarecrowRepository scarecrowRepository;
  private final SensorRepository sensorRepository;
  private final DetectionRepository detectionRepository;
//  private final UserRepository userRepository;
  /**
   * 현재는 허수아비 수를 "작업자 수"로 임시 반환.
   * 이후 AI 모델이 실제 작업자 수를 계산하게 되면 여기서 교체.
   */
  public WorkerResponse getWorkerCount(UUID userUuid) {
    List<Scarecrow> scarecrows = scarecrowRepository.findByUser_UserUuid(userUuid.toString());

    // ✅ 임시 로직: 허수아비 개수를 작업자 수로 반환
    int workers = scarecrows.size();

    // TODO: AI 기능이 완성되면 아래처럼 교체 예정
    // int workers = aiWorkerCountService.countActiveWorkers(userUuid);

    return new WorkerResponse(workers);
  }

  @Transactional(readOnly = true)
  public ScarecrowListResponse getScarecrows(UUID userUuid) {
//    // 1) 유저 정보 조회
//    User user = userRepository.findByUserUuid(userUuid.toString())
//        .orElseThrow(() -> new IllegalArgumentException("User not found: " + userUuid));

    // 2) 내 허수아비 (DB 정렬: created_at DESC)
    List<Scarecrow> myScarecrows =
        scarecrowRepository.findMyScarecrows(userUuid.toString());

    // 3) 같은 마을 허수아비 (DB 정렬: created_at DESC)
    List<Scarecrow> villageScarecrows =
        scarecrowRepository.findVillageScarecrows(1);

    // 4) 내 허수아비 제외
    Set<String> myCrowIds = myScarecrows.stream()
        .map(Scarecrow::getCrowUuid)
        .collect(Collectors.toSet());

    List<Scarecrow> villageFiltered = villageScarecrows.stream()
        .filter(s -> !myCrowIds.contains(s.getCrowUuid()))
        .toList();

    // 5) DTO 변환
    List<ScarecrowItem> myItems = myScarecrows.stream().map(this::toItem).toList();
    List<ScarecrowItem> villageItems = villageFiltered.stream().map(this::toItem).toList();

    return new ScarecrowListResponse(myItems, villageItems);
  }

  private ScarecrowItem toItem(Scarecrow s) {

    var sensor = sensorRepository.findByScarecrow_CrowUuid(s.getCrowUuid()).orElse(null);
    ScarecrowListResponse.ScarecrowItem.Location location =
        (sensor != null) ? new ScarecrowListResponse.ScarecrowItem.Location(sensor.getLatitude(), sensor.getLongitude())
            : null;

    return new ScarecrowItem(
        s.getCrowUuid(),
        s.getCrowName(),
        location,
        (s.getUser() != null) ? s.getUser().getUsername() : null,
        resolveStatus(s),
        s.getUpdatedAt() != null ? s.getUpdatedAt().toString() : null
    );
  }

  @Transactional(readOnly = true)
  public MapResponse getMap(String crowId, UUID userUuid) {
//    // 1) 사용자 확인
//    User user = userRepository.findByUserUuid(userUuid.toString())
//        .orElseThrow(() -> new IllegalArgumentException("User not found: " + userUuid));

    // 2) 허수아비 조회
    Scarecrow crow = scarecrowRepository.findById(crowId)
        .orElseThrow(() -> new IllegalArgumentException("Scarecrow not found: " + crowId));

    // 3) 접근 권한 (본인 것만)
    if (crow.getUser() == null || !userUuid.toString().equals(crow.getUser().getUserUuid())) {
      throw new SecurityException("Forbidden scarecrow access: " + crowId);
    }

    // 4) 최신 센서에서 위치 만들기 (없으면 null)
    var latestOpt = sensorRepository.findByScarecrow_CrowUuid(crowId);
    MapResponse.Location location = latestOpt
        .map(s -> new MapResponse.Location(s.getLatitude(), s.getLongitude()))
        .orElse(null);

    return new MapResponse(
        crow.getCrowUuid(),
        crow.getCrowName(),
        location
    );
  }

  @Transactional(readOnly = true)
  public MapDetailResponse getMapDetail(String crowId, UUID userUuid) {
//    // 0) 사용자 확인 (JWT 붙으면 Authentication에서 꺼내도록 변경)
//    User user = userRepository.findByUserUuid(userUuid.toString())
//        .orElseThrow(() -> new IllegalArgumentException("User not found: " + userUuid));

    // 1) 허수아비 조회
    Scarecrow crow = scarecrowRepository.findById(crowId)
        .orElseThrow(() -> new IllegalArgumentException("Scarecrow not found: " + crowId));

    // 3) 위치 (Sensor 1:1)
    Sensor sensor = sensorRepository.findByScarecrow_CrowUuid(crowId).orElse(null);
    Location location = (sensor != null)
        ? new Location(sensor.getLatitude(), sensor.getLongitude())
        : null;

    // 4) 상태 계산
    String status = resolveStatus(crow);

    // 5) 최근 30일 탐지 이력
    LocalDateTime since = LocalDateTime.now().minusDays(30);
    List<Detection> detections = detectionRepository.findByCrowUuid(crowId, since);

    List<WildlifeItem> wildlife = detections.stream()
        .map(d -> new WildlifeItem(
            String.valueOf(d.getDetectionId()),
            d.getType() != null ? d.getType().name() : null,
            d.getCount(),
            d.getCreatedAt() != null ? d.getCreatedAt().toString() : null,
            d.getSnapshotUrl()
        ))
        .toList();

    return new MapDetailResponse(
        crow.getCrowUuid(),
        crow.getCrowName(),
        location,
        status,
        wildlife
    );
  }

  private String resolveStatus(Scarecrow s) {
    ComponentStatus[] components = {
        s.getCameraStatus(),
        s.getThermalSensorStatus(),
        s.getPirSensorStatus(),
        s.getSpeakerStatus(),
        s.getLightStatus()
    };

    boolean hasError = false;
    boolean hasDisconnected = false;

    for (ComponentStatus c : components) {
      if (c == null) continue;

      if (c == ComponentStatus.ERROR) {
        hasError = true; // 하나라도 ERROR면 critical
        break;
      }
      if (c == ComponentStatus.DISCONNECTED) {
        hasDisconnected = true; // 하나라도 DISCONNECTED면 warning 후보
      }
    }

    if (hasError) return "CRITICAL";
    if (hasDisconnected) return "WARNING";
    return "NORMAL";
  }
}
