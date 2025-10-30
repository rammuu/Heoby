package com.heoby.sensor.repository;

import com.heoby.global.common.entity.Sensor;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.Optional;

public interface SensorRepository extends JpaRepository<Sensor, Long> {

  Optional<Sensor> findByScarecrow_CrowUuid(String crowUuid);
}
