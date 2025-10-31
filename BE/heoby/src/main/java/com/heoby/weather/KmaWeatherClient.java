package com.heoby.weather;

import com.heoby.dashboard.dto.WeatherResponse.ForecastItem;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatusCode;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;
import reactor.util.annotation.Nullable;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.stream.Collectors;

@Component
@RequiredArgsConstructor
public class KmaWeatherClient {

  private final WebClient webClient;

  @Value("${kma.service-key}")
  private String serviceKeyPlain;

  @Value("${kma.base-url}")
  private String baseUrl;

  private static final DateTimeFormatter DATE = DateTimeFormatter.ofPattern("yyyyMMdd");
  private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HHmm");

  public List<ForecastItem> fetch24hForecast(Double lat, Double lon) {
    if (lat == null || lon == null) return List.of();

    var grid = toGrid(lat, lon);
    var nowKst = ZonedDateTime.now(ZoneId.of("Asia/Seoul"));
    var base = latestBaseTime(nowKst);
    String baseDate = base.toLocalDate().format(DATE);
    String baseTime = base.toLocalTime().format(TIME);

    String encodedKey = ensureEncoded(serviceKeyPlain);

    String fullUrl = String.format(
        "%s/getVilageFcst?serviceKey=%s&pageNo=1&numOfRows=1000&dataType=JSON&base_date=%s&base_time=%s&nx=%d&ny=%d",
        baseUrl, encodedKey, baseDate, baseTime, grid.nx(), grid.ny()
    );

    Map<?, ?> raw = webClient.get()
        .uri(fullUrl)
        .retrieve()
        .onStatus(HttpStatusCode::isError, resp ->
            resp.bodyToMono(String.class)
                .defaultIfEmpty("")
                .flatMap(body -> Mono.error(
                    new IllegalStateException("KMA error: " + resp.statusCode() + " body=" + body)
                ))
        )
        .bodyToMono(Map.class)
        .blockOptional()
        .orElse(Map.of());

    List<Map<String, Object>> items = extractItems(raw);
    Map<LocalDateTime, Map<String, String>> byTime = new TreeMap<>();

    for (var it : items) {
      String category = s(it.get("category"));
      String fcstDate = s(it.get("fcstDate"));
      String fcstTime = s(it.get("fcstTime"));
      String fcstValue = s(it.get("fcstValue"));
      if (category == null || fcstDate == null || fcstTime == null) continue;

      LocalDateTime when = LocalDateTime.parse(fcstDate + fcstTime,
          DateTimeFormatter.ofPattern("yyyyMMddHHmm"));
      byTime.computeIfAbsent(when, k -> new HashMap<>()).put(category, fcstValue);
    }

    LocalDateTime from = nowKst.toLocalDateTime();
    LocalDateTime to = from.plusHours(24);

    return byTime.entrySet().stream()
        .filter(e -> !e.getKey().isBefore(from) && !e.getKey().isAfter(to))
        .sorted(Map.Entry.comparingByKey())
        .limit(12)
        .map(e -> toForecast(e.getKey(), e.getValue()))
        .filter(Objects::nonNull)
        .collect(Collectors.toList());
  }

  private static String ensureEncoded(String key) {
    if (key == null) return "";
    return key.contains("%") ? key : URLEncoder.encode(key, StandardCharsets.UTF_8);
  }

  @SuppressWarnings("unchecked")
  private List<Map<String, Object>> extractItems(Map<?, ?> raw) {
    try {
      var resp = (Map<String, Object>) raw.get("response");
      var body = (Map<String, Object>) resp.get("body");
      var items = (Map<String, Object>) body.get("items");
      var list = (List<Map<String, Object>>) items.get("item");
      return (list != null) ? list : List.of();
    } catch (Exception e) {
      return List.of();
    }
  }

  private static String s(Object o) {
    return (o == null) ? null : String.valueOf(o);
  }

  private ForecastItem toForecast(LocalDateTime when, Map<String, String> m) {
    Integer tmp = asInt(m.get("TMP"));
    Integer reh = asInt(m.get("REH"));
    Double wsd = asDouble(m.get("WSD"));
    Integer vec = asInt(m.get("VEC"));
    String sky = m.get("SKY");
    String pty = m.get("PTY");

    Double pcp = parsePrecipMm(m.get("PCP"));
    String windDir = (vec != null) ? degToCompass(vec.doubleValue()) : null;
    String condition = toCondition(pty, sky);

    return new ForecastItem(
        when.toString(),
        tmp,
        reh,
        pcp != null ? pcp : 0.0,
        wsd,
        windDir,
        condition
    );
  }

  private static Integer asInt(@Nullable String v) {
    try { return (v == null) ? null : Integer.valueOf(v); }
    catch (Exception e) { return null; }
  }

  private static Double asDouble(@Nullable String v) {
    try { return (v == null) ? null : Double.valueOf(v); }
    catch (Exception e) { return null; }
  }

  private static Double parsePrecipMm(@Nullable String v) {
    if (v == null) return null;
    if (v.contains("강수없음")) return 0.0;
    return asDouble(v.replace("mm", "").trim());
  }

  /** PTY(강수형태) → SKY(하늘상태) 우선순위 */
  private static String toCondition(@Nullable String pty, @Nullable String sky) {
    if (pty != null) {
      switch (pty) {
        case "1": return "RAIN";
        case "2": return "RAIN_SNOW";
        case "3": return "SNOW";
        case "4": return "SHOWER";
        case "5": return "DRIZZLE";
        case "6": return "SLEET";
        case "7": return "SNOW_SHOWER";
        default: break; // 0 or unknown
      }
    }
    if (sky == null) return "SUNNY";
    return switch (sky) {
      case "1" -> "SUNNY";
      case "3" -> "CLOUDY";
      case "4" -> "OVERCAST";
      default -> "SUNNY";
    };
  }

  /** 발표 기준시각(02,05,08,11,14,17,20,23) 중 현재 이하 가장 가까운 값 */
  private static ZonedDateTime latestBaseTime(ZonedDateTime nowKst) {
    int[] bases = {2, 5, 8, 11, 14, 17, 20, 23};
    ZonedDateTime cand = nowKst.withMinute(0).withSecond(0).withNano(0);
    for (int i = bases.length - 1; i >= 0; i--) {
      if (nowKst.getHour() >= bases[i]) return cand.withHour(bases[i]);
    }
    return cand.minusDays(1).withHour(23);
  }

  /** 풍향(deg) → 16방위 변환 */
  private static String degToCompass(double deg) {
    String[] dirs = {
        "N","NNE","NE","ENE","E","ESE","SE","SSE",
        "S","SSW","SW","WSW","W","WNW","NW","NNW"
    };
    int idx = (int)Math.round(((deg % 360) / 22.5)) & 15;
    return dirs[idx];
  }

  /** 위경도 → 기상청 격자 좌표 변환 */
  private static Grid toGrid(double lat, double lon) {
    double RE = 6371.00877, GRID = 5.0, SLAT1 = 30.0, SLAT2 = 60.0, OLON = 126.0, OLAT = 38.0, XO = 43, YO = 136;
    double DEGRAD = Math.PI / 180.0;
    double re = RE / GRID;
    double slat1 = SLAT1 * DEGRAD, slat2 = SLAT2 * DEGRAD, olon = OLON * DEGRAD, olat = OLAT * DEGRAD;

    double sn = Math.tan(Math.PI * 0.25 + slat2 * 0.5) / Math.tan(Math.PI * 0.25 + slat1 * 0.5);
    sn = Math.log(Math.cos(slat1) / Math.cos(slat2)) / Math.log(sn);
    double sf = Math.tan(Math.PI * 0.25 + slat1 * 0.5);
    sf = Math.pow(sf, sn) * Math.cos(slat1) / sn;
    double ro = Math.tan(Math.PI * 0.25 + olat * 0.5);
    ro = re * sf / Math.pow(ro, sn);

    double ra = Math.tan(Math.PI * 0.25 + lat * DEGRAD * 0.5);
    ra = re * sf / Math.pow(ra, sn);
    double theta = lon * DEGRAD - olon;
    if (theta > Math.PI) theta -= 2.0 * Math.PI;
    if (theta < -Math.PI) theta += 2.0 * Math.PI;
    theta *= sn;

    int nx = (int) Math.floor(ra * Math.sin(theta) + XO + 0.5);
    int ny = (int) Math.floor(ro - ra * Math.cos(theta) + YO + 0.5);
    return new Grid(nx, ny);
  }

  private record Grid(int nx, int ny) {}
}
