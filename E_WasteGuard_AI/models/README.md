# models/

Place your trained custom model checkpoint here as:

```
models/e_waste_yolo.pt
```

The backend (`backend/model_service.py`) automatically loads this file on
startup if it exists.

**If this file is missing**, the application runs in **demo mode**:
it loads a generic COCO-pretrained YOLO model purely so the end-to-end
pipeline (upload → quality check → detection → rules → history) is
runnable and demoable, and the UI/API clearly display:

> "Custom e-waste model not installed — demo detection only."

Generic-model output is never labeled as an accurate e-waste prediction —
detected classes are prefixed `unrecognized_object:<coco_class>` in that
mode.

## Getting a real model here

1. Populate `dataset/` with real images + YOLO labels (see `dataset/README.md`).
2. `python training/train.py`
3. `python training/validate.py --weights runs/e_waste/weights/best.pt`
4. Copy the result:
   ```powershell
   copy runs\e_waste\weights\best.pt models\e_waste_yolo.pt
   ```
5. Restart the backend (`python run.py`).
