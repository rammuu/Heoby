package com.heoby.ai.service;

import org.springframework.stereotype.Service;

import java.time.*;
import java.time.format.DateTimeFormatter;

/** 초기판정: KST 06:00 ~ 18:00 = 낮 */
@Service
public class DayNightService {

  public boolean isDaytime(String utcIso) {
    // ISO8601 문자열을 UTC LocalDateTime으로 파싱
    LocalDateTime utc = LocalDateTime.parse(utcIso, DateTimeFormatter.ISO_DATE_TIME);
    LocalTime kst = utc.atOffset(ZoneOffset.UTC)
        .atZoneSameInstant(ZoneId.of("Asia/Seoul"))
        .toLocalTime();
    return !kst.isBefore(LocalTime.of(6, 0)) && kst.isBefore(LocalTime.of(18, 0));
  }
}
