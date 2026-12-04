# LeafLens AI – Final Results Summary (HACKKSHETRA 3.0 Presentation Reference)

**Project:** LeafLens AI – Plant Disease & Pest-Related Condition Screening System  
**Architecture:** Local-first Monolith (React 19 + Vite 6 + Tailwind v4 + FastAPI + PyTorch `mobilenet_v2` + SQLite)  
**Model Checkpoint:** `backend/models/leaflens_model.pth` (frozen; trained on RTX 4050 Laptop GPU in 10 epochs, `val_acc=0.9809`)

---

## 1. Key Headline Metrics (Verified & Decontaminated)

- **Scope:** 15 classes across **Tomato (10), Potato (3), Bell Pepper (2)** (`22,787` PlantVillage images: `15,522` train / `2,769` val / `4,491` decontaminated test).
- **Decontaminated PlantVillage Test Performance (`n = 4,491`, 5 upstream duplicates removed):**
  - **Accuracy:** **98.40%** (`0.9840`)
  - **Macro Precision:** **0.9820**
  - **Macro Recall:** **0.9850**
  - **Macro F1-Score:** **0.9834**
- **Validation Calibration (`n = 2,769`, `T = 0.65` provisional):**
  - **ECE:** `0.00475` | **Brier Score:** `0.03228` | **Accepted at `0.65`:** `98.34%` (`98.60%` accepted accuracy).
- **Real-Time Latency (Warm-Up Single-Image Medians):**
  - **CPU Inference:** `22.57 ms` | **GPU Inference:** `10.25 ms`
  - **FastAPI E2E (no Grad-CAM):** `42.67 ms` | **FastAPI E2E (with Grad-CAM):** `175.38 ms`
- **Exploratory Field Evaluation (`PlantDoc`, `n = 65` clean samples):**
  - **Exploratory Accuracy:** `26.15%` | **Exploratory Macro F1:** `0.1253` (highlights lab-to-field domain gap).

---

## 2. Updated Decontaminated Per-Class Metrics (`n = 4,491`)

| Class | Support | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|
| `Pepper,_bell___Bacterial_spot` | 166 | 1.0000 | 0.9819 | 0.9909 |
| `Pepper,_bell___healthy` | 283 | 0.9930 | 0.9965 | 0.9947 |
| `Potato___Early_blight` | 164 | 0.9939 | 0.9878 | 0.9908 |
| `Potato___Late_blight` | 212 | 0.9630 | 0.9811 | 0.9720 |
| `Potato___healthy` | 32 | 1.0000 | 1.0000 | 1.0000 |
| `Tomato___Bacterial_spot` | 436 | 0.9818 | 0.9885 | 0.9851 |
| `Tomato___Early_blight` | 215 | 0.9758 | 0.9395 | 0.9573 |
| `Tomato___Late_blight` | 372 | 0.9757 | 0.9704 | 0.9730 |
| `Tomato___Leaf_Mold` | 172 | 0.9771 | 0.9942 | 0.9856 |
| `Tomato___Septoria_leaf_spot` | 337 | 0.9765 | 0.9852 | 0.9808 |
| `Tomato___Spider_mites Two-spotted_spider_mite` | 320 | 0.9550 | 0.9938 | 0.9740 |
| `Tomato___Target_Spot` | 288 | 0.9689 | 0.9722 | 0.9705 |
| `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | 1,100 | 0.9991 | 0.9845 | 0.9918 |
| `Tomato___Tomato_mosaic_virus` | 66 | 0.9706 | 1.0000 | 0.9851 |
| `Tomato___healthy` | 328 | 1.0000 | 1.0000 | 1.0000 |

---

## 3. Final Project Inventory (Frozen for PPT Preparation)

- **Backend (`backend/`):** FastAPI app (`main.py`, `routes.py`, `config.py`), quality validator (`image_validator.py`), preprocessing/inference/uncertainty/guidance/gradcam services, SQLite history (`database.py`), verified guidance JSON (`icar_guidance.json`), trained model (`models/leaflens_model.pth`), unit & E2E suites (`tests/test_api.py`, `tests/run_e2e_verification.py`).
- **Frontend (`frontend/`):** React + Vite + Tailwind app (`src/App.tsx`, `src/services/api.ts`, 6 pages, 10 components, verified `dist/` production build).
- **ML Pipeline & Reports (`ml/`):** `prepare_datasets.py`, `train.py`, `evaluate.py`, `pilot_benchmark.json`, `evaluation_report.json`, `evaluation_report_decontaminated.json`, `confusion_matrix.png`, `confusion_matrix_decontaminated.png`.
- **Documentation:** `README.md`, `LEAFLENS_HACKKSHETRA_PLAN.md`, `LEAFLENS_FINAL_TECHNICAL_AUDIT.md`, `EVALUATION_AND_E2E_REPORT.md`, `LEAFLENS_FINAL_RESULTS_SUMMARY.md`, `.gitignore`.
