# 허비(HEOBY) 프로젝트 Feature 구조

## 프로젝트 개요
AI 비전·열감지 센서·음성 안내 기능을 결합한 자율 감시형 스마트 허수아비 시스템

## Feature 구조 설계

```
src/
├── shared/
│   ├── components/     # 공통 UI 컴포넌트
│   ├── hooks/         # 공통 커스텀 훅
│   ├── utils/         # 유틸리티 함수
│   └── types/         # 공통 타입 정의
│
├── features/
│   ├── auth/          # 회원 관리 & 로그인/로그아웃 (Req.1, Req.2)
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── api/
│   │   └── types/
│   │
│   ├── device/        # 허수아비 장치 관리 (Req.9)
│   │   ├── components/  # DeviceList, DeviceCard, DeviceStatus
│   │   ├── hooks/       # useDevice, useDeviceStatus
│   │   ├── api/
│   │   └── types/
│   │
│   ├── detection/     # AI 감지 기능 (Req.3, Req.4, Req.5)
│   │   ├── components/  # DetectionHistory, DetectionSnapshot
│   │   ├── hooks/       # useWildlifeDetection, useDangerDetection
│   │   ├── api/
│   │   └── types/
│   │
│   ├── alert/         # 알림 & 경고 시스템 (Req.4, Req.6)
│   │   ├── components/  # AlertList, AlertNotification, VoiceAlert
│   │   ├── hooks/       # useAlert, usePushNotification
│   │   ├── api/
│   │   └── types/
│   │
│   ├── monitoring/    # 환경 모니터링 (Req.5, Req.8)
│   │   ├── components/  # EnvironmentMonitor, WorkTimeTracker
│   │   ├── hooks/       # useEnvironment, useHeatstrokeRisk
│   │   ├── api/
│   │   └── types/
│   │
│   ├── broadcast/     # 마을 방송 연동 (Req.6)
│   │   ├── components/  # BroadcastControl, BroadcastHistory
│   │   ├── hooks/       # useBroadcast
│   │   ├── api/
│   │   └── types/
│   │
│   └── dashboard/     # 마을 대시보드 (Req.7)
│       ├── components/  # DashboardMap, HeatMap, StatisticsChart
│       ├── hooks/       # useDashboard, useMapData
│       ├── api/
│       └── types/
│
├── pages/
│   ├── LoginPage.tsx
│   ├── SignupPage.tsx
│   ├── MainPage.tsx
│   ├── DashboardPage.tsx
│   ├── DeviceManagePage.tsx
│   ├── AlertHistoryPage.tsx
│   └── SettingsPage.tsx
│
├── api/
│   ├── client.ts          # axios 인스턴스
│   ├── endpoints.ts       # API 엔드포인트 상수
│   └── websocket.ts       # WebSocket/MQTT 클라이언트
│
├── assets/
│   ├── images/
│   └── icons/
│
└── styles/
    ├── global.css
    └── variables.css
```

## Feature 별 상세 설명

### 1. auth (인증)
**요구사항**: Req.1, Req.2
- 회원 가입/수정/삭제
- 로그인/로그아웃
- 이메일 인증

**주요 컴포넌트**:
- `LoginForm.tsx`
- `SignupForm.tsx`
- `UserProfile.tsx`

**주요 Hook**:
- `useAuth()` - 인증 상태 관리
- `useLogin()` - 로그인 처리

---

### 2. device (장치 관리)
**요구사항**: Req.9
- 허수아비 상태 모니터링
- 네트워크 연결 상태
- 센서 이상 감지

**주요 컴포넌트**:
- `DeviceList.tsx` - 장치 목록
- `DeviceCard.tsx` - 장치 카드
- `DeviceStatusIndicator.tsx` - 상태 표시

**주요 Hook**:
- `useDeviceList()` - 장치 목록 조회
- `useDeviceStatus()` - 실시간 상태 모니터링

---

### 3. detection (AI 감지)
**요구사항**: Req.3, Req.4, Req.5
- 야생동물/침입자 감지
- 낙상/의식 상실 감지
- 환경 위험 감지 (폭우, 폭염, 연기, 침수)

**주요 컴포넌트**:
- `WildlifeDetection.tsx` - 야생동물 감지 내역
- `DangerDetection.tsx` - 위험 상황 감지
- `SnapshotViewer.tsx` - 스냅샷 뷰어

**주요 Hook**:
- `useWildlifeDetection()` - 야생동물 감지
- `useDangerDetection()` - 위험 감지
- `useEnvironmentDetection()` - 환경 위험 감지

---

### 4. alert (알림 시스템)
**요구사항**: Req.4, Req.6
- 긴급 알림
- 모바일 푸시
- 음성 경고

**주요 컴포넌트**:
- `AlertList.tsx` - 알림 목록
- `AlertNotification.tsx` - 실시간 알림 표시
- `VoiceAlertControl.tsx` - 음성 알림 제어

**주요 Hook**:
- `useAlert()` - 알림 관리
- `usePushNotification()` - 푸시 알림
- `useVoiceAlert()` - 음성 알림

---

### 5. monitoring (모니터링)
**요구사항**: Req.5, Req.8
- 실시간 환경 모니터링
- 작업 시간 추적
- 열사병 위험도 계산

**주요 컴포넌트**:
- `EnvironmentMonitor.tsx` - 환경 데이터 표시
- `WorkTimeTracker.tsx` - 작업 시간 추적
- `HeatstrokeRiskIndicator.tsx` - 열사병 위험도

**주요 Hook**:
- `useEnvironmentData()` - 온습도, 기압 등
- `useWorkTimer()` - 작업 시간 관리
- `useHeatstrokeRisk()` - 위험도 계산

---

### 6. broadcast (마을 방송)
**요구사항**: Req.6
- 마을회관 방송 스피커 연동
- 인근 허수아비 동시 경고
- 방송 이력 관리

**주요 컴포넌트**:
- `BroadcastControl.tsx` - 방송 제어
- `BroadcastHistory.tsx` - 방송 이력

**주요 Hook**:
- `useBroadcast()` - 방송 송출
- `useBroadcastHistory()` - 이력 조회

---

### 7. dashboard (대시보드)
**요구사항**: Req.7
- 모든 허수아비 상태 시각화
- 감지 이력 통계
- 지도 기반 히트맵
- 야생동물 출몰 데이터

**주요 컴포넌트**:
- `DashboardMap.tsx` - 지도 뷰
- `HeatMap.tsx` - 폭염 취약구역
- `StatisticsChart.tsx` - 통계 차트
- `WildlifeMap.tsx` - 야생동물 출몰 지도

**주요 Hook**:
- `useDashboardData()` - 전체 데이터
- `useMapData()` - 지도 데이터
- `useStatistics()` - 통계 데이터

---

## 기술 스택 매핑

### 프론트엔드
- **React (PWA)**: 오프라인 동작, 푸시 알림
- **Tailwind CSS**: UI 스타일링
- **WebSocket/MQTT**: 실시간 데이터 수신

### 주요 라이브러리 추천
- `react-query`: 서버 상태 관리
- `zustand`: 클라이언트 상태 관리
- `react-leaflet`: 지도 (GIS)
- `recharts`: 차트/그래프
- `socket.io-client` or `mqtt.js`: 실시간 통신

---

## 개발 우선순위

### Phase 1 (기본 기능)
1. auth - 로그인/회원가입
2. device - 장치 목록/상태
3. dashboard - 기본 대시보드

### Phase 2 (핵심 기능)
4. detection - AI 감지 표시
5. alert - 알림 시스템
6. monitoring - 환경 모니터링

### Phase 3 (고급 기능)
7. broadcast - 방송 연동
8. dashboard - 고급 시각화 (히트맵, GIS)

---

## 폴더 구조 예시

```
features/detection/
├── components/
│   ├── WildlifeDetection/
│   │   ├── index.tsx
│   │   ├── WildlifeDetection.tsx
│   │   └── WildlifeDetection.module.css
│   ├── DangerDetection/
│   └── SnapshotViewer/
├── hooks/
│   ├── useWildlifeDetection.ts
│   ├── useDangerDetection.ts
│   └── useEnvironmentDetection.ts
├── api/
│   └── detectionApi.ts
├── types/
│   └── detection.types.ts
└── index.ts  # export 관리
```
