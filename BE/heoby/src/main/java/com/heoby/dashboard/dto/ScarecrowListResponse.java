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
      @JsonProperty("location") Location location,
      @JsonProperty("owner_name") String ownerName,
      @JsonProperty("status") String status,
      @JsonProperty("updated_at") String updatedAt
  ) {
    public record Location(
        @JsonProperty("lat") Double lat,
        @JsonProperty("lon") Double lon
    ) {}
  }
}