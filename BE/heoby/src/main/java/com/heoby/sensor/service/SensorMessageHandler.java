package com.heoby.sensor.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.heoby.sensor.dto.Dht22Request;
import lombok.RequiredArgsConstructor;
import org.springframework.integration.annotation.ServiceActivator;
import org.springframework.messaging.Message;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class SensorMessageHandler {

  private final SensorService sensorService;
  private final ObjectMapper objectMapper = new ObjectMapper();

  @ServiceActivator(inputChannel = "mqttInputChannel")
  public void handleMqtt(Message<String> msg) {
    String payload = msg.getPayload();
    try {
      Dht22Request req = objectMapper.readValue(payload, Dht22Request.class);
      if (req.deviceId() == null || req.timestamp() == null) {
        System.err.println("[MQTT] ⚠️ Invalid payload: " + payload);
        return;
      }
      sensorService.upsertDhtByDeviceId(req);
    } catch (Exception e) {
      System.err.println("[MQTT] ❌ parse/upsert error: " + e.getMessage() + " | payload=" + payload);
    }
  }
}
