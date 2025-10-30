import { useEffect, useRef, useState } from "react";
import HeobyIcon from "../../../assets/icons/heoby.svg";
import { useHeobyStore } from "../../../store/heobyStore";
import { useAutoSelectHeoby } from "../../heoby/hooks/useAutoSelectHeoby";
import { useHeobyList } from "../../heoby/hooks/useHeoby";

interface MapProps {
  className?: string;
}

export default function Map({ className }: MapProps) {
  const mapRef = useRef<naver.maps.Map | null>(null);
  const markersRef = useRef<naver.maps.Marker[]>([]);
  const infoRef = useRef<naver.maps.InfoWindow | null>(null);

  const selectedHeoby = useHeobyStore((state) => state.selectedHeoby);
  const { data: heobyList } = useHeobyList();

  // 첫 번째 허수아비 자동 선택
  useAutoSelectHeoby();

  const [address, setAddress] = useState("");
  const [_coords, setCoords] = useState<{ lat: number; lng: number } | null>(
    null
  );

  const [_zoom, setZoom] = useState(15);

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

          // // InfoWindow 업데이트
          // if (infoRef.current) {
          //   infoRef.current.setContent(`
          //     <div style="padding: 100px; min-width: 200px;">
          //       <h4 style="margin: 0 0 5px 0;">선택한 위치</h4>
          //       <p style="margin: 0; font-size: 12px;">${addr}</p>
          //       <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">
          //         위도: ${latlng.y.toFixed(6)}<br/>
          //         경도: ${latlng.x.toFixed(6)}
          //       </p>
          //     </div>
          //   `);
          //   infoRef.current.open(mapRef.current!, latlng);
          // }
        }
      }
    );
  };

  // 모든 마커 생성
  const createMarkers = () => {
    if (!mapRef.current || !heobyList) return;

    // 기존 마커 제거
    markersRef.current.forEach((marker) => marker.setMap(null));
    markersRef.current = [];

    // 새로운 마커 생성
    heobyList.forEach((heoby) => {
      const marker = new naver.maps.Marker({
        position: new naver.maps.LatLng(heoby.latitude, heoby.longitude),
        map: mapRef.current!,
        title: heoby.name,
        icon: {
          content: `
            <div style="
              width: 40px;
              height: 40px;
              display: flex;
              align-items: center;
              justify-content: center;
              cursor: pointer;
              position: relative;
            ">
              <img
                src="${HeobyIcon}"
                alt="허수아비"
                style="
                  width: 100%;
                  height: 100%;
                  filter: ${
                    selectedHeoby?.id === heoby.id
                      ? "drop-shadow(0 0 8px #3b82f6) brightness(1.2)"
                      : "drop-shadow(0 2px 4px rgba(0,0,0,0.3))"
                  };
                  transition: all 0.3s ease;
                "
              />
            </div>
          `,
          anchor: new naver.maps.Point(20, 40),
        },
      });

      // 마커 클릭 이벤트
      naver.maps.Event.addListener(marker, "click", () => {
        const latlng = new naver.maps.LatLng(heoby.latitude, heoby.longitude);

        // 지도 중심 이동
        mapRef.current?.panTo(latlng, {
          duration: 500,
          easing: "easeOutCubic",
        });

        // 좌표 상태 업데이트
        setCoords({ lat: heoby.latitude, lng: heoby.longitude });

        // InfoWindow 표시
        if (infoRef.current) {
          infoRef.current.setContent(`
            <div style="padding: 10px; min-width: 200px;">
              <h4 style="margin: 0 0 5px 0;">${heoby.name}</h4>
              <p style="margin: 0; font-size: 12px;">주인: ${heoby.master}</p>
              <p style="margin: 5px 0 0 0; font-size: 11px; color: #666;">
                온도: ${heoby.temperature}°C | 습도: ${heoby.humidity}%<br/>
                배터리: ${heoby.battery}% | 상태: ${heoby.status}
              </p>
            </div>
          `);
          infoRef.current.open(mapRef.current!, latlng);
        }

        // 주소 검색
        searchCoordinateToAddress(latlng);
      });

      markersRef.current.push(marker);
    });
  };

  // 지도 초기화
  const initializeMap = () => {
    const map = new naver.maps.Map("map", {
      center: new naver.maps.LatLng(37.3595316, 127.1052133),
      zoom: 15,
      scrollWheel: false, // 휠 줌 비활성화
      scaleControl: false,
      logoControl: false,
      mapDataControl: false,
      zoomControl: false, // 기본 줌 컨트롤 비활성화
    });

    mapRef.current = map;
    infoRef.current = new naver.maps.InfoWindow({ content: "" });

    // 줌 변경 리스너
    naver.maps.Event.addListener(map, "zoom_changed", () => {
      setZoom(map.getZoom());
    });

    // 마커 생성
    createMarkers();
  };

  // 줌 컨트롤 함수
  // const handleZoomIn = () => {
  //   if (mapRef.current) {
  //     const currentZoom = mapRef.current.getZoom();
  //     mapRef.current.setZoom(currentZoom + 1, true);
  //   }
  // };

  // const handleZoomOut = () => {
  //   if (mapRef.current) {
  //     const currentZoom = mapRef.current.getZoom();
  //     mapRef.current.setZoom(currentZoom - 1, true);
  //   }
  // };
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

  // 허수아비 리스트가 변경될 때 마커 재생성
  useEffect(() => {
    if (mapRef.current) {
      createMarkers();
    }
  }, [heobyList]);

  // 선택된 허수아비 위치로 지도 이동
  useEffect(() => {
    if (!selectedHeoby || !mapRef.current) return;

    const { latitude, longitude } = selectedHeoby;
    const latlng = new naver.maps.LatLng(latitude, longitude);

    // 지도 중심 이동 (부드러운 애니메이션)
    mapRef.current.panTo(latlng, {
      duration: 500,
      easing: "easeOutCubic",
    });

    // 좌표 상태 업데이트
    setCoords({ lat: latitude, lng: longitude });

    // 마커 업데이트 (선택된 마커 강조)
    createMarkers();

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
      // infoRef.current.open(mapRef.current, latlng);
    }

    // 주소 검색
    searchCoordinateToAddress(latlng);
  }, [selectedHeoby]);

  return (
    <div style={{ width: "100%", height: "100%", position: "relative" }}>
      <div
        id="map"
        style={{ width: "100%", height: "100%" }}
        className={`sh ${className ?? ""}`}
      />

      {/* 상단 주소 표시 */}
      {(selectedHeoby || address) && (
        <div
          style={{
            position: "absolute",
            top: "20px",
            left: "50%",
            transform: "translateX(-50%)",
            background: "white",
            padding: "12px 20px",
            borderRadius: "12px",
            boxShadow: "0 2px 8px rgba(0,0,0,0.15)",
            zIndex: 100,
            minWidth: "250px",
            textAlign: "center",
          }}
        >
          {selectedHeoby ? (
            <>
              <h4
                style={{
                  margin: "0 0 5px 0",
                  fontSize: "16px",
                  fontWeight: "bold",
                }}
              >
                {selectedHeoby.name}
              </h4>
              <p style={{ margin: "0", fontSize: "13px", color: "#666" }}>
                {address || "주소 로딩 중..."}
              </p>
              <p
                style={{ margin: "5px 0 0 0", fontSize: "11px", color: "#999" }}
              >
                주인: {selectedHeoby.master} | 상태: {selectedHeoby.status}
              </p>
            </>
          ) : (
            <>
              <h4
                style={{
                  margin: "0 0 5px 0",
                  fontSize: "14px",
                  fontWeight: "bold",
                }}
              >
                선택한 위치
              </h4>
              <p style={{ margin: "0", fontSize: "13px", color: "#666" }}>
                {address || "주소 로딩 중..."}
              </p>
            </>
          )}
        </div>
      )}
    </div>
  );
}
