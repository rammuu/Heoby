# Scarecrow 야생동물 모니터링 플랫폼

Scarecrow는 농경지, 태양광 발전소와 같은 민감 지역에서 야생동물·인간 침입을 탐지하고 억제하기 위한 종단형 컴퓨터 비전 파이프라인입니다. 실시간 RTSP 스트림 또는 녹화 영상을 입력 받아 검출 → 포즈 추정 → 다중 객체 추적 → 이벤트/액추에이션 단계를 거쳐 위험 상황에 대응합니다.

## 주요 특징
- Hydra 기반 계층형 설정 구조 (`model/`, `dataset/`, `runtime/`, `pipeline.yaml`).
- YOLOv11 검출, RTMPose 포즈 정제, Hybrid-SORT + ReID 추적을 하나의 파이프라인으로 통합.
- 검출/키포인트/트랙/룰 기반 이벤트를 공통 데이터 구조로 반환.
- MLflow 연동으로 설정, 지표, 아티팩트 자동 기록.
- black·isort·ruff·mypy·pytest를 포함한 개발 도구 체인과 사전 구성된 pytest 스모크 테스트.

## 빠른 시작
1. **가상환경 구축**
   ```bash
   python -m venv venv
   # Git Bash (Windows)
   source venv/Scripts/activate
   # macOS / Linux
   source venv/bin/activate
   # 런타임 의존성만 설치
   pip install -e .
   # 개발 도구 포함 설치 (선택)
   pip install -e ".[dev]"
   pre-commit install
   ```

2. **환경 변수 설정**
   `.env.example`를 `.env`로 복사한 뒤 RTSP 정보, 웹훅 토큰, 스토리지 경로 등을 채워 넣습니다.

3. **데이터 준비**
   `CONTEXT.md`에 정의된 이름 규칙을 따라 원본 영상을 `data/raw/`에 배치합니다. 전처리 스크립트나 노트북을 사용해 `data/processed/`에 학습/검증/테스트 세트를 구성합니다.

4. **추론 실행**
   ```bash
    python -m src.cli task=infer video=sample.mp4 pipeline.enable_pose=true runtime.device=cuda:0
   ```

5. **추적 성능 평가**
   ```bash
   python -m src.cli task=evaluate dataset=wildlife_dev model.tracker=hybrid_sort
   ```

## 프로젝트 구조
```
data/                 # raw/interim/processed 파티션 (raw는 불변)
notebooks/            # 재시작 후 전체 실행이 가능한 분석 노트북
src/                  # 프로덕션 Python 패키지
  config/             # Hydra/OmegaConf 설정
  models/             # 검출기, 포즈 추정기, 추적기, ReID 모듈
  serving/            # 스트리밍 엔진과 액추에이터
  utils/              # 로깅, 설정, 데이터 구조
tests/                # pytest 스위트
```

## 개발 워크플로
- `CONTEXT.md`와 config 파일을 팀 공통 참조로 활용합니다.
- 실험 스냅샷(설정, git SHA, 데이터 버전, 프로파일러 로그)을 반드시 남깁니다.
- 푸시 전 `tox` 혹은 `make`(필요 시 추가)를 사용해 포맷/린트/타입/테스트를 실행합니다.
- 자격 증명이나 RTSP URL은 커밋하지 말고 `.env` 혹은 시크릿 매니저를 이용합니다.

## 라이선스
현재 공개 라이선스가 지정되지 않았습니다. 외부 공유 전 라이선스를 명시하세요.
