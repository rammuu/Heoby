
from dataclasses import dataclass
from typing import List, Optional
import torch
import numpy as np
from ultralytics import YOLO

@dataclass
class DetectorConfig:
    weights: str = "yolo12n.pt"
    device: str = "cuda"
    conf_thres: float = 0.25
    iou_thres: float = 0.45
    classes: Optional[list] = None
    imgsz: int = 640

class YOLO12Detector:
    def __init__(self, config: DetectorConfig):
        self.cfg = config
        self.model = YOLO(config.weights)  # downloads if missing
        self.device = torch.device(config.device if torch.cuda.is_available() and "cuda" in config.device else "cpu")
        try:
            self.model.to(self.device)
        except Exception:
            pass

    @torch.no_grad()
    def detect(self, frame_bgr: np.ndarray) -> List[dict]:
        res = self.model.predict(
            source=frame_bgr,
            imgsz=self.cfg.imgsz,
            conf=self.cfg.conf_thres,
            iou=self.cfg.iou_thres,
            classes=self.cfg.classes,
            verbose=False,
            device=str(self.device),
        )
        out: List[dict] = []
        if not res:
            return out
        r = res[0]
        if getattr(r, "boxes", None) is None or len(r.boxes) == 0:
            return out
        xyxy = r.boxes.xyxy.detach().cpu().numpy()
        conf = r.boxes.conf.detach().cpu().numpy()
        cls  = r.boxes.cls.detach().cpu().numpy()
        for i in range(xyxy.shape[0]):
            x1, y1, x2, y2 = xyxy[i]
            out.append({
                "bbox": [float(x1), float(y1), float(x2), float(y2)],
                "score": float(conf[i]),
                "label": int(cls[i]),
            })
        return out
