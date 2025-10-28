import { useEffect, useRef, useState } from "react";
import { useHeobyStore } from "../../../store/heobyStore";

export default function Map() {
  const mapRef = useRef<naver.maps.Map | null>(null);
  const markerRef = useRef<naver.maps.Marker | null>(null);
  const infoRef = useRef<naver.maps.InfoWindow | null>(null);

  const selectedHeoby = useHeobyStore((state) => state.selectedHeoby);

  const [address, setAddress] = useState("");
  const [coords, setCoords] = useState<{ lat: number; lng: number } | null>(
    null
  );

  // 좌표를 주소로 변환
  const searchCoordinateToAddress = (latlng: naver.maps.LatLng) => {
    if (!window.naver?.maps?.Service) return;

    naver.maps.Service.reverseGeocode(
      {
        coords: latlng,
        orders: [
          naver.maps.Service.OrderType.ADDR,
          naver.maps.Service.OrderType.ROAD_ADDR,
        ].join(","),
      },
      (status, response) => {
        if (status !== naver.maps.Service.Status.OK) {
          setAddress("주소를 찾을 수 없습니다.");
          return;
        }

        const result = response.v2;
        const items = result.results;
        const addressItem = items[0];

        if (addressItem) {
          const addr =
            addressItem.land?.name ||
            addressItem.region.area1.name + " " + addressItem.region.area2.name;
          setAddress(addr);

          // InfoWindow 업데이트
          if (infoRef.current) {
            infoRef.current.setContent(`
              <div style="padding: 10px; min-width: 200px;">
                <h4 style="margin: 0 0 5px 0;">선택한 위치</h4>
                <p style="margin: 0; font-size: 12px;">${addr}</p>
                <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">
                  위도: ${latlng.y.toFixed(6)}<br/>
                  경도: ${latlng.x.toFixed(6)}
                </p>
              </div>
            `);
            infoRef.current.open(mapRef.current!, latlng);
          }
        }
      }
    );
  };

  // 지도 초기화
  const initializeMap = () => {
    const map = new naver.maps.Map("map", {
      center: new naver.maps.LatLng(37.3595316, 127.1052133),
      zoom: 15,
    });

    mapRef.current = map;
    infoRef.current = new naver.maps.InfoWindow({ content: "" });

    // 초기 마커 생성
    const marker = new naver.maps.Marker({
      position: new naver.maps.LatLng(37.3595316, 127.1052133),
      map: map,
    });
    markerRef.current = marker;

    // 지도 클릭 시 마커 이동 및 좌표 표시
    map.addListener("click", (e: naver.maps.PointerEvent) => {
      const coord = e.coord;
      const latlng = new naver.maps.LatLng(coord.y, coord.x);

      setCoords({ lat: coord.y, lng: coord.x });

      // 마커 위치 업데이트
      if (markerRef.current) {
        markerRef.current.setPosition(latlng);
      }

      searchCoordinateToAddress(latlng);
    });
  };

  // Naver Maps 스크립트 동적 로드
  useEffect(() => {
    // 이미 로드되어 있으면 바로 초기화
    if (window.naver?.maps) {
      initializeMap();
      return;
    }

    const script = document.createElement("script");
    script.src = `https://oapi.map.naver.com/openapi/v3/maps.js?ncpKeyId=${
      import.meta.env.VITE_NCP_APIGW_API_KEY_ID
    }&submodules=geocoder`;
    script.async = true;
    script.onload = () => initializeMap();
    script.onerror = () => {
      console.error("Naver Maps 스크립트 로드 실패");
    };

    document.head.appendChild(script);

    return () => {
      // cleanup
      if (script.parentNode) {
        script.parentNode.removeChild(script);
      }
    };
  }, []);

  // 선택된 허수아비 위치로 지도 이동
  useEffect(() => {
    if (!selectedHeoby || !mapRef.current || !markerRef.current) return;

    const { latitude, longitude } = selectedHeoby;
    const latlng = new naver.maps.LatLng(latitude, longitude);

    // 지도 중심 이동 (부드러운 애니메이션)
    mapRef.current.panTo(latlng, {
      duration: 500,
      easing: "easeOutCubic",
    });

    // 마커 위치 업데이트
    markerRef.current.setPosition(latlng);

    // 좌표 상태 업데이트
    setCoords({ lat: latitude, lng: longitude });

    // InfoWindow 업데이트 (허수아비 정보 표시)
    if (infoRef.current) {
      infoRef.current.setContent(`
        <div style="padding: 10px; min-width: 200px;">
          <h4 style="margin: 0 0 5px 0;">${selectedHeoby.name}</h4>
          <p style="margin: 0; font-size: 12px;">주인: ${selectedHeoby.master}</p>
          <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">
            온도: ${selectedHeoby.temperature}°C | 습도: ${selectedHeoby.humidity}%<br/>
            배터리: ${selectedHeoby.battery}% | 상태: ${selectedHeoby.status}
          </p>
        </div>
      `);
      infoRef.current.open(mapRef.current, latlng);
    }

    // 주소 검색
    searchCoordinateToAddress(latlng);
  }, [selectedHeoby]);

  return (
    <div style={{ width: "100%", height: "100%" }}>
      <div
        id="map"
        style={{ width: "100%", height: "100%" }}
        className="rounded-4xl sh"
      />

      {/* 좌표 정보 표시 */}
      {coords && (
        <div
          style={{
            position: "absolute",
            top: "20px",
            left: "20px",
            background: "white",
            padding: "15px",
            borderRadius: "8px",
            boxShadow: "0 2px 6px rgba(0,0,0,0.3)",
          }}
        >
          <h3 style={{ margin: "0 0 10px 0", fontSize: "16px" }}>
            선택한 위치
          </h3>
          <p style={{ margin: "5px 0", fontSize: "14px" }}>
            <strong>주소:</strong> {address || "로딩 중..."}
          </p>
          <p style={{ margin: "5px 0", fontSize: "12px", color: "#666" }}>
            위도: {coords.lat.toFixed(6)}
          </p>
          <p style={{ margin: "5px 0", fontSize: "12px", color: "#666" }}>
            경도: {coords.lng.toFixed(6)}
          </p>
        </div>
      )}
    </div>
  );
}
