package com.heoby.dashboard.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record MapResponse(
    @JsonProperty("scarecrow_uuid") String scarecrowUuid,
    @JsonProperty("name") String name,
    @JsonProperty("location") Location location,
    @JsonProperty("status") String status
) {
  public record Location(
      @JsonProperty("lat") Double lat,
      @JsonProperty("lon") Double lon
  ) {}
}

