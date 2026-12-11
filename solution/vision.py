"""Photo specialist: VehiDE-trained YOLO (if weights exist) + perceptual hash for reuse detection."""
from pathlib import Path
from PIL import Image

WEIGHTS = Path(__file__).parent / "artifacts" / "vision_artifacts" / "best.pt"
_model = None

def dhash(path):
    px = list(Image.open(path).convert("L").resize((9, 8)).getdata())
    return f"{int(''.join('1' if px[r*9+c] > px[r*9+c+1] else '0' for r in range(8) for c in range(8)), 2):016x}"

def analyse(path):
    global _model
    out = dict(analysed=False, detections=[], dhash=dhash(path))
    if WEIGHTS.is_file():
        from ultralytics import YOLO
        _model = _model or YOLO(str(WEIGHTS))
        res = _model(str(path), conf=0.25, verbose=False)[0]
        out.update(analysed=True, detections=[dict(label=res.names[int(b.cls)], confidence=round(float(b.conf), 2), bbox=[float(v) for v in b.xyxy[0].tolist()]) for b in res.boxes])
    return out
