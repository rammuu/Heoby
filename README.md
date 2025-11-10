# Scarecrow 야생동물 모니터링 플랫폼

Scarecrow는 농경지나 발전 시설 주변에서 야생동물·인간 침입을 탐지하고 대응하기 위한 종단형 컴퓨터 비전 파이프라인입니다. 실시간 RTSP 스트림 또는 녹화 영상을 입력 받아 `검출 → 포즈 → 추적 → 이벤트` 단계를 거쳐 위험 상황을 감지합니다.

## 주요 특징
- Hydra 기반 설정 계층 (`model/`, `dataset/`, `runtime/`, `pipeline.yaml`).
- YOLOv11 검출, RTMPose 기반 포즈 추정, Hybrid-SORT + ReID 추적 통합.
- 검출/키포인트/트랙/이벤트를 공통 데이터 구조로 반환.
- MLflow와 연동 가능한 실험 스냅샷(구성, 지표, 아티팩트) 로깅 준비.
- black·isort·ruff·mypy·pytest를 포함한 개발 도구 체인과 테스트 스위트.

## 빠른 시작
1. **가상환경 생성**
   ```bash
   # conda 권장
   conda create -n scarecrow python=3.10
   conda activate scarecrow
   # 또는 Git Bash (Windows)에서 venv 사용
   # python -m venv .venv && source .venv/Scripts/activate
   pip install -e .
   pip install -e ".[dev]"      # 선택: 개발 도구
   pre-commit install
   ```

2. **환경 변수 설정**  
   `.env.example`를 참고해 `.env`를 만들고 RTSP, 알림 토큰, 스토리지 경로 등을 채웁니다.

3. **데이터 준비**  
   1) AI Hub 원본 구조를 유지한 채 `data/aihub_wildlife/` 등에 내려받습니다.  
   2) COCO 변환 + 이미지 정리는 `python -m src.data.prepare_aihub_wildlife --raw-root data/aihub_wildlife --output-dir data/processed/wildlife_coco`  
   3) YOLO 형식 변환은 `python -m src.data.convert_aihub_to_yolo --annotations data/processed/wildlife_coco/annotations/all.json --images-root data/processed/wildlife_coco/images --output-dir data/processed/wildlife_yolo`

4. **추론 스모크 테스트**
   ```bash
   python -m src.cli task=infer runtime.input_source=data/raw/sample.mp4 \
       pipeline.enable_pose=false pipeline.enable_reid=false
   ```

## 모델 학습 워크플로 (GPU 3 고정)

1. **GPU 마스킹**
   ```bash
   export CUDA_VISIBLE_DEVICES=3
   ```
   이후 PyTorch·Ultralytics·MMPose는 선택된 GPU 하나만 `cuda:0`으로 인식합니다.

2. **야생동물/인간 검출 (Ultralytics YOLO)**
   ```bash
   export CUDA_VISIBLE_DEVICES=3
   python -m src.cli task=train_detection detection.run_name=wildlife_v1 \
       detection.data_yaml=data/processed/wildlife_yolo/data.yaml \
       detection.model=yolo11s.pt detection.epochs=50 detection.batch=16
   ```
   학습이 끝나면 `experiments/runs/detect/<run>/metrics.md`에 mAP/Precision/Recall이 누적됩니다.

   체크포인트 검증을 반복하고 싶다면:
   ```bash
   export CUDA_VISIBLE_DEVICES=3
   python -m src.cli task=validate_detection
   ```

3. **인체 포즈 (MMPose RTMPose, top-down)**
   ```bash
   export CUDA_VISIBLE_DEVICES=3
   python -m src.cli task=train_pose \
       pose.config_path=configs/rtmpose/body_2d_keypoint/rtmpose-s_8xb64-210e_coco-256x192.py \
       pose.work_dir=experiments/runs/pose/rtmpose_v1
   ```
   `tools/train.py`와 `tools/test.py`는 MMPose 리포지터리 기준이므로 해당 스크립트가 있는 환경에서 실행해야 합니다.

   평가와 메트릭 기록:
   ```bash
   export CUDA_VISIBLE_DEVICES=3
   python -m src.cli task=validate_pose \
       pose.val_metrics_json=experiments/runs/pose/rtmpose_v1/val_metrics.json
   ```
   결과는 `experiments/runs/pose/.../metrics.md`에 AP(OKS) 지표로 추가됩니다.

4. **메트릭 관리**  
   `metrics.md` 파일은 append-only 표로 관리되며, 각 실행 시 새로운 행이 추가됩니다. 히스토리 보전을 위해 파일을 삭제하지 않는 것이 좋습니다.

## 프로젝트 구조
```
data/                 # raw/interim/processed 파티션 (raw는 불변)
notebooks/            # 01/02 파이프라인 노트북 (restart+run-all 지향)
src/                  # 프로덕션 Python 패키지
  config/             # Hydra/OmegaConf 설정
  models/             # 검출기, 포즈, 추적기, ReID 모듈
  training/           # 학습/루프/실험 보일러플레이트
  serving/            # 스트리밍 엔진과 액추에이터
  utils/              # 로깅, 설정, 데이터 구조, 메트릭 툴
experiments/
  runs/               # YOLO/RTMPose 실행 결과 및 metrics.md
  reports/            # 수동 리포트/노트
tests/                # pytest 스위트
```

## 개발 워크플로
- `CONTEXT.md`와 config 파일을 항상 참고하며 작업합니다.
- 실험 시 config, git SHA, 데이터 버전, 프로파일링 로그를 함께 남깁니다.
- 커밋 전 `pytest`, `ruff`, `mypy`, `black`, `isort` 등을 실행해 품질을 유지합니다.
- 자격 증명 및 RTSP URL은 `.env`나 비밀 관리 도구로 관리하고, 코드/깃에는 올리지 않습니다.

## 라이선스
현재 공개 라이선스가 지정되어 있지 않습니다. 외부 배포 전에 라이선스를 명시하세요.

## Falldown TCN Pipeline

0. **Manifest 생성 (선택 권장)**
   ```bash
   python -m src.preprocess.create_manifest \
     --raw-root /home/j-k13e106/S13P31E106/data/111.시니어_이상행동_모니터링_데이터 \
     --output /home/j-k13e106/S13P31E106/data/processed/falldown/manifest.parquet \
     --include-images

   python -m src.preprocess.verify_manifest \
     --manifest /home/j-k13e106/S13P31E106/data/processed/falldown/manifest.parquet
   ```
   > `create_manifest`는 원천/라벨 폴더를 스캔해 `split, media_type, path, frame_idx, label, bbox` 등을 담은 Parquet을 생성합니다.  
   > `--include-images` 플래그를 주면 이미지 기반 라벨(`이미지_*`)도 함께 병합할 수 있습니다.

1. **클립 생성**
   ```bash
   python -m src.data167.build_clips \
     --video-root /path/to/1.Training/원천데이터/동영상/Abnormal_Behavior_Falldown/outside \
     --video-json-root /path/to/1.Training/라벨링데이터/동영상/Abnormal_Behavior_Falldown_0917_add/outside \
     --out data/falldown_clips/train_outside \
     --clip-lens 32 64 --stride 16 --save-npy
   ```
> --video-root와 --video-json-root에는 실제 압축 해제 경로를 넣어야 합니다.

2. **Temporal CNN 학습**
   ```bash
   python -m src.training.train_tcn \
     --index data/falldown_clips/train_outside/index.csv \
     --output runs/tcn \
     --epochs 20 \
     --device cuda
   ```

3. **오프라인 추론**
   ```bash
   python -m src.infer.offline_video \
     --video path/to/video.mp4 \
     --cls-checkpoint runs/tcn/<run>/best.pt \
     --out runs/events.json
   ```

4. **평가 기록**
   ```bash
   python -m src.training.evaluate_events \
     --gt path/to/gt_events.json \
     --pred runs/events.json \
     --run-id demo \
     --tracker botsort
   ```
