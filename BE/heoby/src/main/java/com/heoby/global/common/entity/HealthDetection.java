package com.heoby.global.common.entity;

import com.heoby.global.common.enums.HealthType;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.LocalDateTime;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Table(name = "Health_detection")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class HealthDetection {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long healthDetectionId;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "crow_uuid")
    private Scarecrow scarecrow;

    @Enumerated(EnumType.STRING)
    private HealthType healthType;

    private LocalDateTime createdAt;

}
