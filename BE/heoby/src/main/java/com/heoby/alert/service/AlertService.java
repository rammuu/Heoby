package com.heoby.alert.service;

import com.heoby.alert.repository.AlertRepository;
import com.heoby.fcm.repository.DeviceTokenRepository;
import com.heoby.fcm.service.FcmPushService;
import com.heoby.global.common.entity.Alert;
import com.heoby.global.common.entity.Detection;
import com.heoby.global.common.entity.Scarecrow;
import com.heoby.global.common.entity.Sensor;
import com.heoby.global.common.entity.User;
import com.heoby.global.common.enums.AlertSeverity;
import com.heoby.global.common.enums.Role;
import com.heoby.detection.repository.DetectionRepository;
import com.heoby.scarecrow.repository.ScarecrowRepository;
import com.heoby.sensor.repository.SensorRepository;
import com.heoby.user.repository.UserRepository;
import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AlertService {

  private final AlertRepository alertRepository;
  private final UserRepository userRepository;
  private final ScarecrowRepository scarecrowRepository;
  private final SensorRepository sensorRepository;
  private final DetectionRepository detectionRepository;
  private final DeviceTokenRepository deviceTokenRepository;
  private final FcmPushService fcmPushService;

  /** (옵션) 관리자 UUID를 환경변수/프로퍼티로 주입. 비어있으면 sender=null */
  @Value("${alert.admin-uuid:}")
  private String adminUuid;

  /**
   * 감지/이벤트 입력을 받아 Alert를 저장하고
   * 수신자(허수아비 소유자 + 같은 마을 이장)에게 FCM을 발송.
   *
   * @param crowUuid      허수아비 UUID (필수)
   * @param detectionId   Detection PK (null 가능)
   * @param severity      CRITICAL / WARNING / INFO (필수)
   * @param type          "WILD_ANIMAL", "INTRUDER", ... (null 가능)
   * @param title         표시용 제목 (null/blank면 message 사용)
   * @param message       표시/저장 본문 (필수)
   * @param confidence    (선택) AI 신뢰도
   * @param thumbnailUrl  (선택) 썸네일 URL (없으면 detection.snapshotUrl 시도)
   */
  @Transactional
  public void emitDetectionAlert(
      String crowUuid,
      Long detectionId,
      AlertSeverity severity,
      String type,
      String title,
      String message,
      Double confidence,
      String thumbnailUrl
  ) {
    // 1) 허수아비
    Scarecrow crow = scarecrowRepository.findById(crowUuid)
        .orElseThrow(() -> new IllegalArgumentException("Scarecrow not found: " + crowUuid));

    // 2) 위치(선택)
    Sensor sensor = sensorRepository.findByScarecrow_CrowUuid(crowUuid).orElse(null);
    Double lat = (sensor != null) ? sensor.getLatitude() : null;
    Double lon = (sensor != null) ? sensor.getLongitude() : null;

    // 3) 감지 상세(선택)
    Detection detection = (detectionId != null)
        ? detectionRepository.findById(detectionId).orElse(null)
        : null;

    // 4) sender(관리자)
    User sender = (adminUuid != null && !adminUuid.isBlank())
        ? userRepository.findByUserUuid(adminUuid).orElse(null)
        : null;

    // 5) 수신자: 소유자 + 같은 마을 이장(1명)
    User owner = crow.getUser();
    Optional<User> leaderOpt = Optional.empty();
    if (owner != null) {
      leaderOpt = userRepository.findLeaderInSameVillageAs(owner.getUserUuid(), Role.LEADER);
    }

    Set<User> receivers = new HashSet<>();
    if (owner != null) receivers.add(owner);
    leaderOpt.ifPresent(receivers::add);

    // 6) 수신자별 Alert 저장 + FCM 발송
    for (User receiver : receivers) {
      String alertUuid = UUID.randomUUID().toString();

      Alert alert = Alert.builder()
          .alertUuid(alertUuid)
          .sender(sender)
          .receiver(receiver)
          .crowUuid(crowUuid)
          .detectionId(detectionId)
          .severity(severity)
          .message(message)
          .createdAt(LocalDateTime.now())
          .isRead(Boolean.FALSE)
          .build();

      alertRepository.save(alert);

      // 활성 토큰 수집
      List<String> tokens = deviceTokenRepository.findByUserUuidAndEnabledTrue(receiver.getUserUuid())
          .stream()
          .map(dt -> dt.getToken())
          .filter(Objects::nonNull)
          .distinct()
          .collect(Collectors.toList());
      if (tokens.isEmpty()) {
        continue; // 토큰 없으면 푸시 스킵 (DB 저장은 이미 완료)
      }

      // Notification 타이틀/본문
      String notiTitle = switch (severity) {
        case CRITICAL -> "⚠️ 긴급 알림";
        case WARNING  -> "주의 알림";
        default       -> "알림";
      };
      String notiBody = (title != null && !title.isBlank()) ? title : message;

      // FCM data payload (널/빈 값은 FCM 서비스에서 한 번 더 sanitize)
      Map<String, String> data = new LinkedHashMap<>();
      data.put("alert_uuid", alertUuid);
      data.put("severity", severity.name());

      String finalType = (type != null && !type.isBlank())
          ? type
          : (detection != null && detection.getType() != null ? detection.getType().name() : "UNKNOWN");
      data.put("type", finalType);

      data.put("message", message);
      data.put("crow_uuid", crowUuid);
      data.put("scarecrow_name", (crow.getCrowName() != null) ? crow.getCrowName() : "");
      data.put("occurred_at", alert.getCreatedAt().toString());

      String thumb = (thumbnailUrl != null && !thumbnailUrl.isBlank())
          ? thumbnailUrl
          : (detection != null ? String.valueOf(detection.getSnapshotUrl()) : "");
      data.put("thumbnail_url", thumb);

      if (confidence != null) data.put("confidence", String.valueOf(confidence));
      if (lat != null) data.put("lat", String.valueOf(lat));
      if (lon != null) data.put("lon", String.valueOf(lon));

      // 7) 멀티캐스트 발송 (서비스 내부에서 500 청크/중복/재시도/무효 토큰 비활성화 처리)
      fcmPushService.sendToTokens(tokens, notiTitle, notiBody, data);
    }
  }
}
