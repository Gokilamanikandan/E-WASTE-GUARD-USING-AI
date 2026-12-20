# Model Training Guide — E-WasteGuard AI

## 1. Prepare the dataset
See `dataset/README.md`. You need real images + YOLO-format labels under
`dataset/images/{train,val,test}` and `dataset/labels/{train,val,test}`.

Validate before training:
```powershell
python training/dataset_check.py
```

If you have a flat folder of raw image+label pairs to split:
```powershell
python training/split_dataset.py --source raw_data --dest dataset --train 0.7 --val 0.2 --test 0.1
```

## 2. Train
```powershell
python training/train.py --epochs 100 --imgsz 640
```

Configurable via flags or environment variables (EWG_EPOCHS, EWG_IMGSZ,
EWG_BATCH, EWG_DEVICE, EWG_WORKERS, EWG_PATIENCE). CPU is used automatically
if no CUDA GPU is available — nothing is hard-coded to require a GPU.

Output: `runs/e_waste/weights/best.pt` (and `last.pt`), plus training curves
and sample batches under `runs/e_waste/`.

## 3. Validate
```powershell
python training/validate.py --weights runs/e_waste/weights/best.pt --split test
```

Reports **real, computed** Precision, Recall, mAP@50, mAP@50-95, and
per-class mAP, plus a confusion matrix and PR-curve plots saved to the run
directory. See the top of `training/validate.py` for the exact definitions
of each metric — mAP is not the same thing as classification accuracy, and
this project never conflates the two.

## 4. Predict on a single image
```powershell
python training/predict.py --weights runs/e_waste/weights/best.pt --source test.jpg
```

## 5. Install the trained model
```powershell
copy runs\e_waste\weights\best.pt models\e_waste_yolo.pt
python run.py
```

The backend picks up `models/e_waste_yolo.pt` automatically on startup and
switches from demo mode to custom-model mode.

## 6. If performance is poor
```
Collect more data
        ↓
Fix annotations
        ↓
Balance classes
        ↓
Add difficult examples (low light, occlusion, damage)
        ↓
Retrain
        ↓
Evaluate again
```

Do not report a metric you have not actually measured — always re-run
`training/validate.py` on a held-out split after changes and report the
numbers it prints.
