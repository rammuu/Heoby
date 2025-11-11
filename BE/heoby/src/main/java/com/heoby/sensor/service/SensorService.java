package com.heoby.sensor.service;

import com.heoby.global.common.entity.Sensor;
import com.heoby.global.common.enums.ComponentStatus;
import com.heoby.scarecrow.repository.ScarecrowRepository;
import com.heoby.sensor.repository.SensorRepository;
import com.heoby.sensor.dto.Dht22Request;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;

@Service
@RequiredArgsConstructor
public class SensorService {

  private final ScarecrowRepository scarecrowRepository;
  private final SensorRepository sensorRepository;

  @Transactional
  public void upsertDhtByDeviceId(Dht22Request req) {
    var crow = scarecrowRepository.findBySerialNumber(req.deviceId()).orElse(null);
    if (crow == null) {
      System.err.println("Scarecrow not found: " + req.deviceId());
      return;
    }

    var sensor = sensorRepository.findByScarecrow_CrowUuid(crow.getCrowUuid())
        .orElseGet(() -> Sensor.builder().scarecrow(crow).build());

    sensor.setTemperature(req.temperature());
    sensor.setHumidity(req.humidity());

    if (req.timestamp() != null) {
      var ts = LocalDateTime.ofInstant(Instant.ofEpochSecond(req.timestamp()), ZoneOffset.UTC);
      sensor.setUpdatedAt(ts);
      if (sensor.getCreatedAt() == null) sensor.setCreatedAt(ts);
    }

    sensorRepository.save(sensor);

    if (crow.getThermohygrometerSensorStatus() != ComponentStatus.CONNECTED) {
      crow.setThermohygrometerSensorStatus(ComponentStatus.CONNECTED);
      scarecrowRepository.save(crow);
    }

    System.out.println("Updated " + crow.getSerialNumber() +
        " → Temp=" + req.temperature() + ", Humi=" + req.humidity());
  }
}
