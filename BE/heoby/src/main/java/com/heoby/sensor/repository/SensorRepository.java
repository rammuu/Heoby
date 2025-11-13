package com.heoby.sensor.repository;

import com.heoby.global.common.entity.Scarecrow;
import com.heoby.global.common.entity.Sensor;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface SensorRepository extends JpaRepository<Sensor, Long> {

  Optional<Sensor> findByScarecrow_CrowUuid(String crowUuid);
  List<Sensor> findByScarecrow_CrowUuidIn(List<String> crowUuids);
  Optional<Sensor> findTopByScarecrowOrderByUpdatedAtDesc(Scarecrow scarecrow);
}
