# NOTES

## Resuming on another machine
1. `git clone https://.../S13P31E106.git` (or `git pull` if repo already exists).
2. `conda create -n scarecrow python=3.10 && conda activate scarecrow`.
3. `pip install -e "."` (and `pip install -e ".[dev]"` for tooling).
4. Mount/copy AI-Hub datasets so paths referenced in README exist.
5. Run the CLI commands in README (clip builder -> train_tcn -> infer -> evaluate).

## Falldown quick commands
- Build clips (training outside):
  ```bash
  python -m src.data167.build_clips     --video-root "/path/to/1.Training/원천데이터/동영상/Abnormal_Behavior_Falldown/outside"     --video-json-root "/path/to/1.Training/라벨링데이터/동영상/Abnormal_Behavior_Falldown_0917_add/outside"     --out data/falldown_clips/train_outside     --clip-lens 32 64 --stride 16 --save-npy
  ```
- Train TCN:
  ```bash
  python -m src.training.train_tcn     --index data/falldown_clips/train_outside/index.csv     --output runs/tcn     --epochs 20     --device cuda
  ```
- Offline inference:
  ```bash
  python -m src.infer.offline_video     --video sample.mp4     --cls-checkpoint runs/tcn/<run>/best.pt     --out runs/events.json
  ```
- Evaluate:
  ```bash
  python -m src.training.evaluate_events     --gt gt_events.json     --pred runs/events.json     --run-id demo     --tracker botsort
  ```
