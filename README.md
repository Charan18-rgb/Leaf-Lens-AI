# LeafLens AI – Plant Disease & Pest-Related Condition Screening System

Built for **HACKKSHETRA 3.0** (24-Hour Offline Hackathon at Vidyavardhaka College of Engineering, Mysuru).  
A software-only, local-first web application for preliminary screening of **Tomato, Potato, and Bell Pepper** leaves.

---

## Key Features

- **Pre-Inference Quality Gatekeeper:** Rejects invalid magic bytes, oversized files (>10 MB), low-resolution (<128×128 px), blurry (Laplacian variance), dark, overexposed, and low-contrast photographs before ML inference.
- **15-Class Deep Learning Screening:** Trained on the `mohanty/PlantVillage` (`color` config) 15-class subset covering Tomato (10), Potato (3), and Bell Pepper (2).
- **Honest Uncertainty & Crop-Hint Handling:** Softmax threshold rejection (`0.65` provisional) routes uncertain cases to local Krishi Vigyan Kendras (KVKs). Optional `crop_hint` never overrides model evidence and instead surfaces a verification warning on conflict.
- **Optional Grad-CAM Explainability:** Displays the original leaf image, standalone Grad-CAM heatmap, and combined overlay (explicitly noting activation-only limitations).
- **Source-Backed Agricultural Guidance:** Traceable to TNAU Agritech Portal, ICAR-IIHR, ICAR-CPRI, and ICAR KVK referrals—zero fabricated pesticide dosages.
- **Local History & Analytics (Optional):** Anonymized SQLite scan log and Recharts summary dashboard.

---

## Architecture & Technology Stack

- **Frontend:** React 19, Vite 6, TypeScript, Tailwind CSS v4, Lucide React, Recharts.
- **Backend:** Python 3.14, FastAPI, Pydantic, OpenCV, Pillow, SQLite3.
- **ML Pipeline:** PyTorch (`2.14.1+cu126` / CPU compatible), Torchvision (`MobileNetV2` primary / `CustomLeafCNN` fallback), Scikit-learn, Matplotlib.

---

## Dataset References & Licenses

1. **PlantVillage (`mohanty/PlantVillage`, `color` config)** — **CC BY-SA 3.0**  
   - Training, validation, and in-domain testing using published `leaf_id`-grouped splits (`43,596` train + `10,709` test = `54,305` total images; 15-class subset = `22,787` images).
2. **Original PlantDoc (`pratikkayal/PlantDoc-Dataset`)** — **CC BY 4.0**  
   - Used strictly for exploratory cross-domain field evaluation after MD5 duplicate auditing.

---

## Setup & Execution Commands

### 1. Backend Setup
```powershell
cd backend
pip install -r requirements.txt
python -m pytest -v
uvicorn app.main:app --reload --port 8000
```

### 2. Dataset Preparation & Model Training
```powershell
# Download & export PlantVillage (15 classes) + audit Original PlantDoc
python ml/prepare_datasets.py --data-root data --scope 15

# H3 Pilot Benchmark (10% subset, 2 epochs)
python ml/train.py --data-dir data/plantvillage --arch mobilenet_v2 --pretrained --freeze-backbone --pilot --epochs 2

# Full Training (Path A: MobileNetV2 with progressive unfreezing)
python ml/train.py --data-dir data/plantvillage --arch mobilenet_v2 --pretrained --freeze-backbone --unfreeze-epoch 4 --epochs 10 --batch-size 64 --out-model backend/models/leaflens_model.pth

# Path B Fallback (From-scratch Custom 5-Layer CNN)
python ml/train.py --data-dir data/plantvillage --arch custom_cnn --epochs 12 --out-model backend/models/leaflens_model.pth

# Evaluation (PlantVillage test + threshold sweep + PlantDoc exploratory + Confusion Matrix PNG)
python ml/evaluate.py --model-path backend/models/leaflens_model.pth
```

### 3. Frontend Setup
```powershell
cd frontend
npm install
npm run dev      # http://localhost:5173 (proxies /api to port 8000)
npm run build    # Production build check
```

### 4. End-to-End Verification
```powershell
python backend/tests/run_e2e_verification.py
```

---

## Limitations & Disclaimer

- Evaluates **only** 15 supported categories across Tomato, Potato, and Bell Pepper (Indian chilli varieties are not supported).
- Blur, brightness, and softmax confidence do **not** reliably detect non-leaf or out-of-distribution photographs.
- Models trained on PlantVillage exhibit domain shift on cluttered real-world field photos.
- **LeafLens AI is a preliminary screening tool only and does not replace certified agricultural diagnosis.**
