---

```md
# Project Context — Scarecrow (Wildlife Monitoring/Deterrence)

## Models & Stages
- **Detection**: YOLOv11 for animal/human detection (xyxy boxes, class id, confidence).
- **Pose**: RTMpose for (optional) keypoints to refine behavior filters.
- **Tracking**: Hybrid-SORT + Re-ID embedding for stable IDs across frames.
- **Actuation**: On risk events, trigger siren/lights/alerts (decoupled via async queue).
- **Key tracking metric**: HOTA (plus MOTA/IDF1/ID-switches). :contentReference[oaicite:0]{index=0}

## Camera & Video Notes (Raspberry Pi Camera Module 3 NoIR Wide)
- Sensor: **Sony IMX708 ~12MP (4608×2592 stills)**; Wide/NoIR variants available. HDR and PDAF autofocus supported. :contentReference[oaicite:1]{index=1}
- **Common video modes** (official): **1080p50**, **720p100**, **480p120**. Higher fps at lower resolutions. :contentReference[oaicite:2]{index=2}
- HDR video mode can reduce effective resolution (e.g., **~2304×1296** reported). Evaluate HDR on/off as separate scenarios. :contentReference[oaicite:3]{index=3}
- Pi 5 note: H.264 HW encoder is not exposed like older SoCs; **encoding may be software** → watch CPU load; prefer raw/YUV path to the model when possible. :contentReference[oaicite:4]{index=4}

## Data & Schemas
- Video shards: `cam={id}_date={yyyymmdd}_time={HHMMSS}_loc={site}.mp4`
- Detection labels: COCO JSON; fixed `category_id` mapping via `src/config/dataset/labels.yaml`.
- Tracking: MOT format (txt) or COCO+`track_id`.
- Pose: COCO keypoints (Kx3).
- **Raw data is immutable** (`data/raw`); processed for train/serve in `data/processed`.
- Validate all tables with `pandera`/`pydantic` before training/serving.

## Repository Layout (canonical)
```

scarecrow/
README.md
CONVENTIONS.md           # team code style & workflow rules
CONTEXT.md               # this file: always reference in chats
pyproject.toml           # black/isort/ruff/mypy/pytest
.pre-commit-config.yaml
.env.example             # RTSP, tokens; NEVER commit secrets
data/{raw,interim,processed}/
notebooks/               # EDA & prototypes (restart+run-all safe)
src/
config/{model/,dataset/,runtime/,pipeline.yaml}
data/       # loaders, schema checks, format converters
features/   # pre/augment/ROI/masking
models/     # yolo_v11.py, rtm_pose.py, reid_head.py, tracker_hsort.py
training/   # loops, callbacks, schedulers
evaluation/ # mAP/HOTA/MOTA/IDF1/OKS + latency/FPS
serving/    # streaming engine, actuators
utils/      # logging, seeding, profiling
cli.py      # `python -m src ...`
tests/        # pytest: data/model/serving smoke tests

````

## Config (Hydra/OmegaConf)
- One **snapshot per run** (config + data version + git SHA).
- Keys: `model`, `dataset`, `training`, `runtime`, `logging`, `tracker`, `pipeline`.

**Examples**
```yaml
# src/config/pipeline.yaml
pipeline:
  enable_pose: true
  enable_reid: true
  enable_actuator: true
  nms_agnostic: false
  iou_threshold: 0.5
order: [detect, pose, track, postprocess, act]
````

```yaml
# src/config/model/yolo.yaml
name: yolo_v11
weights: artifacts/yolo_v11_wildlife.pt
img_size: 1280
conf: 0.25
iou: 0.5
max_det: 300
device: "cuda:0"
half: true
```

```yaml
# src/config/model/rtmpose.yaml
name: rtm_pose
weights: artifacts/rtmpose_animal.pth
input_size: [256, 192]
flip_test: false
oks_thr: 0.7
device: "cuda:0"
```

```yaml
# src/config/model/tracker.yaml
name: hybrid_sort
max_age: 30
min_hits: 3
iou_match_thresh: 0.3
reid_match_thresh: 0.4
motion_model: kalman
```

## Pipeline I/O Contracts

* `Detection`: `List[Detection{box: xyxy, score: float, cls: int}]`
* `Pose`: `List[Pose{keypoints: np.ndarray[K,3], id: Optional[int]}]`
* `Track`: `List[Track{id:int, box: xyxy, cls:int, conf:float, emb: np.ndarray[D]}]`

**Minimal inference loop**

```python
def infer(frame: np.ndarray, cfg) -> dict:
    dets  = yolo.detect(frame, cfg.model.yolo)
    poses = rtm.pose(frame, dets, cfg.model.rtm_pose) if cfg.pipeline.enable_pose else None
    tracks = tracker.update(dets, poses, cfg.model.tracker, reid=cfg.pipeline.enable_reid)
    events = postprocess(tracks, poses, rules=cfg.pipeline)
    if cfg.pipeline.enable_actuator:
        actuator.dispatch(events)
    return {"dets": dets, "poses": poses, "tracks": tracks, "events": events}
```

## Metrics & Targets

* **Detection**: mAP@[.5:.95], per-class AP. (Camera Module 3 officially supports 1080p video; start at 720p/1080p for real-time.) ([Raspberry Pi][1])
* **Pose**: OKS-mAP / PCK@.5.
* **Tracking**: **HOTA**, MOTA, IDF1, ID-switches. ([publications.rwth-aachen.de][2])
* **Serving**: FPS(avg), **latency p95**, memory footprint, dropped frames.

## **Performance / Resource Guide (updated)**

* **Default input resolution**: **1280×720**, batch=1, FP16 (when available).
* **Latency/FPS targets**:

  * **Latency avg ≤ 66 ms** (≈ **FPS ≥ 15**).
  * **Latency p95 ≤ 120 ms**.
* **Step-up rule**: Achieve targets at 720p → then try **1080p** and compare **FPS/latency + accuracy (AP/HOTA/IDF1)**; keep the best trade-off for field use. (CM3 official common modes include **1080p50**; higher frame rates require lower resolutions.) ([Raspberry Pi][1])
* **HDR**: Evaluate **HDR on/off separately**; HDR may cap resolution around **~2304×1296** on CM3 per reports. ([forums.raspberrypi.com][3])
* **Encoding path**: On **Raspberry Pi 5**, H.264 may be **software**-encoded; if CPU is a bottleneck, bypass encoding and feed raw frames to the model (or use lower-bitrate/alt codecs). ([forums.raspberrypi.com][4])
* **Profiling**: Upload `torch.profiler`/`cProfile` reports with stage timings (**capture → preproc → infer → track → output/encode**).

## Experiment Tracking (MLflow)

* Log: commit SHA, data version, full config snapshot, metrics, artifacts (model, pipeline, schema, labelmap), profiling report.
* Run name/tag: `{date}_{task}_{model}_{data}_{sha8}`.

## Code Quality

* Format/Lint/Type: black + isort + ruff + mypy(strict) via pre-commit.
* Public APIs must have type hints and Google/NumPy style docstrings.
* No hard-coded paths/tokens/devices in code; use config or ENV.

## Tracker + ReID Policy

* Match order: IoU first → ReID(cosine) second (thresholds in config).
* ID policy: `max_age`/`min_hits` consistent; scene cut ⇒ ID reset.
* Reference: Hybrid-SORT with independent ReID shows strong HOTA/IDF1. ([arXiv][5])

## CLI Examples

```bash
# train detection
python -m src train task=det model=yolo dataset=aihub_wildlife training.seed=42

# train/apply pose
python -m src train task=pose model=rtmpose dataset=aihub_pose
python -m src infer video=path/to/cam01.mp4 pipeline.enable_pose=true

# evaluate tracking
python -m src evaluate task=track dataset=mot_wildlife model.tracker=hybrid_sort

# realtime serving
python -m src serve stream.rtsp="rtsp://user:pwd@ip/stream" runtime.device=cuda:0
```

## How to talk to the AI assistant (Copilot/Codex) in this repo

Always reference this file and configs in prompts.

* Bootstrap:

  ```
  @workspace For this project, always consult #CONTEXT.md and #src/config/**/*.
  Create/modify files by explicit path, then propose tests under /tests.
  ```
* Tasks:

  ```
  @workspace Implement #src/models/yolo_v11.py wrapper using config keys.
  Input: np.ndarray(BGR) frame → Output: List[Detection(xyxy, score, cls)].
  Include type hints, docstrings, exceptions, and a to_detections() helper.
  ```
* Tests:

  ```
  @workspace Create smoke tests: tests/models/test_yolo_v11.py and
  tests/serving/test_engine.py with 10 dummy frames and latency p95 assertions.
  ```

## Safety & Privacy

* RTSP URLs, webhook tokens, GPS/PII never committed. Use `.env` + secrets manager.
* Anonymize farm/site identifiers in any public artifacts.

```
## Falldown Dataset Workflow

1. Build clips (per split):
   python -m src.data167.build_clips --video-root /path/to/<split>/원천데이터/동영상/Abnormal_Behavior_Falldown/outside --video-json-root /path/to/<split>/라벨링데이터/동영상/Abnormal_Behavior_Falldown_0917_add/outside --out data/falldown_clips/<split> --clip-lens 32 64 --stride 16 --save-npy
2. Train TCN: python -m src.training.train_tcn --index data/falldown_clips/<split>/index.csv --output runs/tcn --epochs 20 --device cuda
3. Inference: python -m src.infer.offline_video --video video.mp4 --cls-checkpoint runs/tcn/<run>/best.pt --out runs/events.json
4. Evaluate: python -m src.training.evaluate_events --gt gt.json --pred runs/events.json --run-id <id>

