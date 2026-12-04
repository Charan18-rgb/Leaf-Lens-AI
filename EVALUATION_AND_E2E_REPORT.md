# LeafLens AI – Model Evaluation & End-to-End Verification Report (Corrected)

**Model Checkpoint:** `backend/models/leaflens_model.pth` (`mobilenet_v2`, ImageNet pretrained + progressive fine-tuning, `224×224`, **unchanged**)  
**Hardware Used:** NVIDIA GeForce RTX 4050 Laptop GPU (6,141 MiB VRAM, CUDA 12.6, `torch 2.14.1+cu126`)  
**PlantVillage Revision:** `9e97599868962bd0079b8db4b7f1efa9185fa1e7` (`color` config, `CC BY-SA 3.0`)  
**PlantDoc Commit:** `5467f6012d78d1c446145d5f582da6096f852ae8` (`CC BY 4.0`)

---

## 1. PlantVillage Test Leakage Resolution (`4,496 → 4,491`)

Auditing `mohanty/PlantVillage`'s published `splits/color_train.txt` vs `splits/color_test.txt` identified **5 overlapping test images** (`3` train/test overlaps, `2` val/test overlaps) sharing exact MD5 hashes and physical `leaf_id`s with `train` or `val`. All 5 were excluded from the decontaminated evaluation **without modifying or retraining the model**:

| Exported Test File | Upstream Path | Class | `leaf_id` | MD5 Hash | Overlap Reason |
|---|---|---|---|---|---|
| `test\Tomato___healthy\test_577.jpg` | `raw/color/Tomato___healthy/068e324c-faf6-40d6-8f83-578907f1cac5___GH_HL Leaf 466.1.JPG` | `Tomato___healthy` | `fallback_GH_HL Leaf 466.1` | `b85cf2c967dd3f8cc9dcd4b8e082634c` | `train\Tomato___healthy\train_1891.jpg` |
| `test\Tomato___healthy\test_600.jpg` | `raw/color/Tomato___healthy/d2ce7896-6fa4-45e6-96c5-d162da0e3e1c___GH_HL Leaf 220.JPG` | `Tomato___healthy` | `fallback_GH_HL Leaf 220` | `b87faa4de20dfb94b3e881efc647ad38` | `train\Tomato___healthy\train_2403.jpg` |
| `test\Tomato___Late_blight\test_4141.jpg` | `raw/color/Tomato___Late_blight/5f21282c-e2ef-4c4a-ace1-b5701fe7effc___GHLB2 Leaf 8999.JPG` | `Tomato___Late_blight` | `fallback_GHLB2 Leaf 8999` | `83312c9575f9c4b0918129b586422720` | `val\Tomato___Late_blight\val_2723.jpg` |
| `test\Tomato___Late_blight\test_4142.jpg` | `raw/color/Tomato___Late_blight/bd4f09bd-ee85-4ab1-bce0-8cde3fdd7f1b___GHLB_PS Leaf 23.7 Day 13.jpg` | `Tomato___Late_blight` | `fallback_GHLB_PS Leaf 23.7 Day 13` | `f1d20ce2d1ad39c66fbd4851bebe0455` | `train\Tomato___Late_blight\train_15330.jpg` |
| `test\Tomato___Late_blight\test_4363.jpg` | `raw/color/Tomato___Late_blight/5de6da85-f8c4-48c4-b463-3e6bd78884cc___GHLB_PS Leaf 24 Day 16.jpg` | `Tomato___Late_blight` | `fallback_GHLB_PS Leaf 24 Day 16` | `adbcb4ce8cc53ad534eaccda07f08ac5` | `val\Tomato___Late_blight\val_2629.jpg` |

---

## 2. Original vs. Decontaminated PlantVillage Test Metrics

| Metric | Original Test (`n = 4,496`) | Decontaminated Test (`n = 4,491`) |
|---|---:|---:|
| **Accuracy** | `0.9840` | **`0.9840`** (`0.983968`) |
| **Macro Precision** | `0.9820` | **`0.9820`** (`0.982012`) |
| **Macro Recall** | `0.9851` | **`0.9850`** (`0.985046`) |
| **Macro F1-Score** | `0.9835` | **`0.9834`** (`0.983443`) |

- **Updated Classes:** `Tomato___Late_blight` (`n=372`: Precision `0.9757`, Recall `0.9704`, F1 `0.9730`); `Tomato___healthy` (`n=328`: Precision `1.0000`, Recall `1.0000`, F1 `1.0000`). All other 13 classes remain unchanged.
- **Confusion Matrix Images:** Original [ml/confusion_matrix.png](file:///d:/HackKshetra3.0/ml/confusion_matrix.png) | Decontaminated [ml/confusion_matrix_decontaminated.png](file:///d:/HackKshetra3.0/ml/confusion_matrix_decontaminated.png) | JSON [ml/evaluation_report_decontaminated.json](file:///d:/HackKshetra3.0/ml/evaluation_report_decontaminated.json).

---

## 3. Validation Confidence Calibration (`T = 0.65` Provisional)

The `0.65` threshold was selected provisionally **before** training and test evaluation:
- **Validation Set (`n = 2,769`):** Accuracy `0.9809`, **ECE = `0.00475`**, **Brier Score = `0.03228`**, **`98.34%`** accepted at `0.65` (`98.60%` accepted accuracy).
- **Test Set (`n = 4,496`):** ECE = `0.00544`, Brier Score = `0.02486`, `98.31%` accepted at `0.65` (`99.10%` accepted accuracy).
- **OOD Limitation:** Softmax confidence cannot reliably reject OOD inputs (random noise tested at `0.9478`).

---

## 4. Exploratory Cross-Domain PlantDoc Evaluation (`65` Clean Samples)

- **Exploratory Accuracy:** `0.2615` (`17/65`) | **Exploratory Macro F1:** `0.1253`
- Confirms lab-to-field domain shift and noisy repository labels ([data/plantdoc_audit.json](file:///d:/HackKshetra3.0/data/plantdoc_audit.json)).

---

## 5. Corrected 14-Scenario End-to-End Report

Note on Scenario #2 (`test_4089.jpg`, true label `Tomato___Late_blight`):
- **API Pipeline:** Successful (`200 OK`, TNAU guidance + Grad-CAM returned).
- **Image Processing:** Successful (`224×224` normalization + quality pass).
- **Model Classification:** **Incorrect for this individual sample** (predicted `Tomato: Early Blight` at `0.8523` confidence).

| # | Scenario | API / Pipeline Status | Classification / Behaviour Observation |
|---:|---|---|---|
| 1 | Healthy tomato leaf (`test_493.jpg`) | **PASS** | Correct (`Tomato: Healthy`, `conf=0.9999`, screening disclaimer + Grad-CAM) |
| 2 | Diseased tomato leaf (`test_4089.jpg`, Late Blight) | **PASS** (Pipeline) | **Model Misclassification:** predicted `Early Blight` (`conf=0.8523`); API, Grad-CAM & guidance worked |
| 3 | Potato leaf (`test_1111.jpg`, Early Blight) | **PASS** | Correct (`Potato: Early Blight`, `conf=0.9996`, CPRI/TNAU guidance) |
| 4 | Bell pepper leaf (`test_3923.jpg`, Bacterial Spot) | **PASS** | Correct (`Bell Pepper: Bacterial Spot`, `conf=0.9989`, KVK limitation note) |
| 5 | Blurry image | **PASS** | Rejected pre-inference (`rejected_quality: blurry`) |
| 6 | Dark image | **PASS** | Rejected pre-inference (`rejected_quality: too_dark`) |
| 7 | Very small image (`64×64`) | **PASS** | Rejected pre-inference (`rejected_quality: low_resolution`) |
| 8 | Invalid file | **PASS** | HTTP `400` (magic-byte check) |
| 9 | Oversized file (`>10 MB`) | **PASS** | HTTP `413` |
| 10 | Non-leaf geometric grid | **PASS** (Pipeline) | `low_confidence` (`conf=0.3314`); OOD rejection not guaranteed |
| 11 | Unsupported crop (`Apple Scab Leaf`) | **PASS** (Pipeline) | `low_confidence` (`conf=0.6005`); OOD rejection not guaranteed |
| 12 | Synthetic random-noise PNG | **PASS** (Pipeline) | **OOD Limitation Confirmed:** `status=success`, `conf=0.9478` |
| 13 | Missing model checkpoint | **PASS** | HTTP `503` on `/api/health` and `/api/analyze` |
| 14 | `crop_hint` mismatch (`Potato` on Tomato leaf) | **PASS** | Preserves `Tomato` prediction + sets `crop_mismatch_warning=True` |
