package com.heoby.dashboard.service;

import com.heoby.dashboard.dto.DashboardWorkerResponse;
import com.heoby.global.common.entity.Scarecrow;
import com.heoby.scarecrow.repository.ScarecrowRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class DashboardService {

  private final ScarecrowRepository scarecrowRepository;

  /**
   * 현재는 허수아비 수를 "작업자 수"로 임시 반환.
   * 이후 AI 모델이 실제 작업자 수를 계산하게 되면 여기서 교체.
   */
  public DashboardWorkerResponse getWorkerCount(UUID userUuid) {
    List<Scarecrow> scarecrows = scarecrowRepository.findByUser_UserUuid(userUuid.toString());

    // ✅ 임시 로직: 허수아비 개수를 작업자 수로 반환
    int workers = scarecrows.size();

    // TODO: AI 기능이 완성되면 아래처럼 교체 예정
    // int workers = aiWorkerCountService.countActiveWorkers(userUuid);

    return new DashboardWorkerResponse(workers);
  }
}
