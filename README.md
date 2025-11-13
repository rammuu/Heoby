# Scarecrow (Falldown + Wildlife Monitoring)

Scarecrow는 농경지·산업 시설 주변의 야생동물/사람 침입을 실시간으로 감시하기 위한 종단형 컴퓨터 비전 파이프라인입니다. RTSP/파일 영상을 입력받아 `검출 → 포즈/트래킹 → 이벤트 감지` 단계를 거쳐 위험 상황을 로그와 알림으로 제공합니다. 이 문서는 현재까지의 Falldown TCN 파이프라인 진행 상황과 실행 절차를 정리한 문서입니다.

## 주요 구성요소

| 모듈 | 설명 |
| --- | --- |
| `src/preprocess` | AI-Hub 원천/라벨 JSON을 통합해 manifest 생성 |
| `src/data167/build_clips.py` | manifest/CSV를 읽어 고정 길이 클립(mp4/npz) 생성 |
| `src/training/train_tcn.py` | Temporal CNN을 학습하고 체크포인트/로그 저장 |
| `src/infer/offline_video.py` | YOLOv12 + BotSort/ByteTrack + TCN + 히스테리시스로 이벤트 생성 |
| `src/training/evaluate_events.py` | 예측 이벤트 vs. GT 이벤트 비교 (F1, 지연, FP/h) |

## 환경 준비

```bash
# 서버(jupyter03) 권장
conda create -n scarecrow python=3.10
conda activate scarecrow
pip install -e .
pip install -e ".[dev]"
pre-commit install
```

필요 환경 변수는 `.env.example` 기반으로 `.env`에 작성하세요. 민감 정보는 git에 올리지 않습니다.

## Falldown 파이프라인

### 0. Manifest 생성
```bash
python -m src.preprocess.create_manifest \
  --raw-root /data/111.시니어_이상행동_모니터링_데이터 \
  --output data/processed/falldown/manifest.parquet \
  --include-images
python -m src.preprocess.verify_manifest --manifest data/processed/falldown/manifest.parquet
```

### 1. GT 이벤트 변환
AI-Hub JSON(`annotations.object`)을 evaluator가 읽을 수 있는 `{ "events": [...] }` 형식으로 변환해야 합니다.
```bash
python - <<'PY'
import json, sys
from pathlib import Path
src, dst, fps = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
objects = json.loads(src.read_text(encoding="utf-8")).get("annotations", {}).get("object", [])
events = []
for obj in objects:
    start = obj.get("startFrame") or obj.get("startPosition", {}).get("keyFrame")
    end = obj.get("endFrame") or obj.get("endPosition", {}).get("keyFrame")
    if start is None or end is None:
        continue
    events.append({
        "start_ms": int(float(start) / fps * 1000),
        "end_ms": int(float(end) / fps * 1000),
        "type": obj.get("actionType", obj.get("actionName", "fall"))
    })
dst.write_text(json.dumps({"events": events}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{dst} -> {len(events)} events")
PY data/.../FD_Out_xxx.json data/.../FD_Out_xxx_events.json 30.0
```

### 2. 클립 생성
```bash
python -m src.data167.build_clips \
  --video-root /path/to/1.Training/원천데이터/동영상/Abnormal_Behavior_Falldown/outside \
  --video-json-root /path/to/1.Training/라벨링데이터/동영상/Abnormal_Behavior_Falldown_0917_add/outside \
  --out data/falldown_clips/train_outside \
  --clip-lens 32 64 --stride 16 --save-npy
```
`data/falldown_clips/train_outside/index.csv`가 TCN 학습 입력입니다.

### 3. TCN 학습
```bash
python -m src.training.train_tcn \
  --index data/falldown_clips/train_outside/index.csv \
  --output runs/tcn \
  --epochs 20 \
  --batch-size 8 \
  --clip-size 112 \
  --pos-weight 2.0 \
  --device cuda \
  --run-id falldown_tcn_v1
```
학습 과정은 `reports/progress_training.md`, `runs/tcn/<run>/tb`에 기록됩니다.

### 4. 오프라인 추론
```bash
CUDA_VISIBLE_DEVICES=3 python -m src.infer.offline_video \
  --video data/.../FD_Out_xxx.mp4 \
  --det-weights yolo12n.pt \
  --det-conf 0.18 \
  --det-classes 0 \
  --cls-checkpoint runs/tcn/falldown_tcn_v1/best.pt \
  --clip-len 64 \
  --tau 0.6 --tau-low 0.4 --n-consec 5 --m-consec 5 --cooldown 15 \
  --out runs/tcn/falldown_tcn_v1/FD_Out_xxx_pred.json \
  --debug  # (옵션) per-frame det/track/score 출력
```
필요 시 `--det-conf`, `--tau` 등을 조정해 GT 이벤트와 겹치도록 튜닝합니다.

### 5. 이벤트 평가
```bash
python -m src.training.evaluate_events \
  --gt data/.../FD_Out_xxx_events.json \
  --pred runs/tcn/falldown_tcn_v1/FD_Out_xxx_pred.json \
  --run-id falldown_tcn_v1_FD_Out_xxx
```
`reports/progress_eval.md`에 F1/지연/FP/h가 누적됩니다. 예측 타임라인이 GT와 겹치지 않으면 F1=0이므로, 필요 시 두 JSON의 `start_ms/end_ms`를 비교하며 임계값을 조정하십시오.

## 현재 진행 상황 (2025-11 기준)
- `manifest.parquet` + `data/falldown_clips/train_outside` 생성 완료.
- `runs/tcn/falldown_tcn_v1` 학습 완료 (best F1≈0.65). 추가 튜닝 시 `progress_training.md`에 로그를 누적하세요.
- `src/infer/offline_video.py`는 모든 임계값을 CLI로 제어 가능하며 `--debug` 지원.
- GT JSON 변환 필수 (`*_events.json`). 변환 없이 `evaluate_events`를 돌리면 F1=0.
- Mac 환경에서 코드/노트 편집 가능하나, 학습·추론은 서버(jupyter03)에서 실행 권장. git pull/push로 동기화하세요.

## 기타
- wildlife YOLO/RTMPose 학습은 기존 README 절차와 동일하며 Falldown 파이프에도 동일한 환경을 재사용합니다.
- 테스트/배포 전 `pytest`, `ruff`, `mypy`, `black`, `isort`를 실행하고, `.env` 정보가 노출되지 않도록 주의하세요.
