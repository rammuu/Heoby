package com.heoby.global.config;

import com.google.auth.oauth2.GoogleCredentials;
import com.google.firebase.FirebaseApp;
import com.google.firebase.FirebaseOptions;
import jakarta.annotation.PostConstruct;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.util.StringUtils;

import java.io.ByteArrayInputStream;
import java.io.FileInputStream;
import java.util.List;

@Configuration
public class FirebaseConfig {

  @Value("${GOOGLE_APPLICATION_CREDENTIALS:}")
  private String googleCredPath;

  @PostConstruct
  public void init() throws Exception {
    if (!FirebaseApp.getApps().isEmpty()) return;

    GoogleCredentials creds;

    if (StringUtils.hasText(googleCredPath)) {
      try (var in = new FileInputStream(googleCredPath)) {
        creds = GoogleCredentials.fromStream(in)
            .createScoped(List.of("https://www.googleapis.com/auth/firebase.messaging"));
      }
    } else {
      // 마지막 안전장치: OS 환경변수/ADC 시도(없으면 예외)
      creds = GoogleCredentials.getApplicationDefault()
          .createScoped(List.of("https://www.googleapis.com/auth/firebase.messaging"));
    }

    FirebaseOptions options = FirebaseOptions.builder()
        .setCredentials(creds)
        .build();

    FirebaseApp.initializeApp(options);
  }
}
