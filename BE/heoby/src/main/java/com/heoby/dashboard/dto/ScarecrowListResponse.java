package com.heoby.dashboard.dto;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

public record ScarecrowListResponse(
    @JsonProperty("my_scarecrows") List<ScarecrowItem> myScarecrows,
    @JsonProperty("village_scarecrows") List<ScarecrowItem> villageScarecrows
) {
  public record ScarecrowItem(
      @JsonProperty("scarecrow_uuid") String scarecrowUuid,
      @JsonProperty("name") String name,
      @JsonProperty("owner_name") String ownerName,
      @JsonProperty("status") String status,
      @JsonProperty("created_at") String createdAt // ISO-8601(+09:00) 문자열로 내려줌
  ) {}
}