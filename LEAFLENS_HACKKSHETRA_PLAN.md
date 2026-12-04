# LeafLens AI – Plant Disease and Pest-Related Condition Screening System (Revision 5 – Final Documentation Freeze)

**Event:** HACKKSHETRA 3.0 (24-Hour Offline Hackathon)  
**Organising Institution:** Vidyavardhaka College of Engineering (VVCE), Mysuru  
**Domain:** AI for Precision Agriculture / Healthcare  
**Team Size:** 3–4 Members  
**Document Status:** **PLANNING PHASE ONLY (Revision 5 – Frozen Blueprint)** — *No code, no dataset downloads, no model training, no weight generation, no prototype, no repository initialization.*

---

## 1. Project Overview & Objectives

**LeafLens AI** is a software-only, local-first web application for **Plant Disease and Pest-Related Condition Screening** from uploaded plant-leaf photographs. It acts strictly as an accessible preliminary screening and awareness tool—never as a substitute for certified agricultural diagnosis.

### Objectives
1. **Verified Scope:** Train and evaluate on a 15-class subset covering **Tomato (10), Potato (3), and Bell Pepper (2)**, including both fungal/bacterial/viral diseases and one pest-related condition (*Two-spotted spider mite* on tomato). We explicitly **do not** claim support for Indian chilli varieties.
2. **Honest Uncertainty & Language:** Reject invalid or poor-quality images before inference, communicate low-confidence predictions transparently, and clearly separate healthy-class screening (*"No supported disease pattern detected"*) from confirmed disease-free guarantees.
3. **Traceable Agricultural Guidance:** Provide plain-language symptoms and preventive measures backed by verified Indian agricultural extension publications, referring users to their local Krishi Vigyan Kendra (KVK) wherever disease-specific official references are unavailable.
4. **Offline-First Execution:** Run 100% locally (React + FastAPI + PyTorch + SQLite) with zero mandatory external APIs or IoT/hardware components.
5. **Hackathon Compliance:** Perform all dataset downloading, preprocessing, model training, and software development strictly within the 24-hour event.

---

## 2. Functional Requirements & MVP Hierarchy

The system **must remain fully demonstrable even if every Optional feature is removed**.

| Feature | Priority | Details |
| :--- | :--- | :--- |
| **Plant Image Upload & Preview** | **Mandatory MVP** | Drag-and-drop / file picker, preview, replace, JPG/JPEG/PNG, max 10 MB, optional `crop_hint`. |
| **Image Quality Validation** | **Mandatory MVP** | Magic-byte signature check, min `128×128` px, Laplacian blur, brightness, and contrast checks. |
| **Classification Model** | **Mandatory MVP** | PyTorch CNN trained during the event on the supported classes. |
| **Prediction & Uncertainty Output** | **Mandatory MVP** | Crop, condition, healthy/pest/disease framing, calibrated threshold rejection, `crop_hint` mismatch warning. |
| **Disease/Pest Info & Guidance** | **Mandatory MVP** | Plain-language symptoms, verified preventive guidance, source links, and KVK referral. |
| **Grad-CAM Activation Overlay** | **Optional** | Visual model activation heatmap; **never** allowed to delay the core classifier. |
| **Prediction History** | **Optional** | Local SQLite log (zero PII). |
| **Analytics Dashboard** | **Optional** | Basic Recharts summary of local scans. |
| **Auth / Cloud / IoT / YOLO** | **Excluded** | Excluded due to 24-hour offline software-only scope. |

---

## 3. Crop and Condition Scope (15-Class Provisional Scope)

Explicitly scoped to **Tomato, Potato, and Bell Pepper** (matching PlantVillage's exact taxonomy). Note that `Tomato___Spider_mites Two-spotted_spider_mite` is classified and presented in the UI as a **pest-related condition**, not a microbial disease.

| # | Crop | Exact PlantVillage Class Name | Category Type | Published Count (Color) |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Tomato** | `Tomato___Bacterial_spot` | Disease (Bacterial) | 2,127 |
| 2 | **Tomato** | `Tomato___Early_blight` | Disease (Fungal) | 1,000 |
| 3 | **Tomato** | `Tomato___Late_blight` | Disease (Oomycete) | 1,909 |
| 4 | **Tomato** | `Tomato___Leaf_Mold` | Disease (Fungal) | 952 |
| 5 | **Tomato** | `Tomato___Septoria_leaf_spot` | Disease (Fungal) | 1,771 |
| 6 | **Tomato** | `Tomato___Spider_mites Two-spotted_spider_mite` | **Pest-Related Condition** | 1,676 |
| 7 | **Tomato** | `Tomato___Target_Spot` | Disease (Fungal) | 1,404 |
| 8 | **Tomato** | `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | Disease (Viral) | 5,357 |
| 9 | **Tomato** | `Tomato___Tomato_mosaic_virus` | Disease (Viral) | 373 |
| 10 | **Tomato** | `Tomato___healthy` | Healthy Screening | 1,591 |
| 11 | **Potato** | `Potato___Early_blight` | Disease (Fungal) | 1,000 |
| 12 | **Potato** | `Potato___Late_blight` | Disease (Oomycete) | 1,000 |
| 13 | **Potato** | `Potato___healthy` | Healthy Screening | 152 |
| 14 | **Bell Pepper** | `Pepper,_bell___Bacterial_spot` | Disease (Bacterial) | 997 |
| 15 | **Bell Pepper** | `Pepper,_bell___healthy` | Healthy Screening | 1,478 |
| **Total** | **3 Crops** | **15 Classes** | **11 Diseases, 1 Pest, 3 Healthy** | **22,787** *(~42.0% of 54,305)* |

### Class Imbalance Analysis
`Tomato___Tomato_Yellow_Leaf_Curl_Virus` (5,357 images) outnumbers `Potato___healthy` (152 images) by **35.2:1**, and `Tomato___Tomato_mosaic_virus` has 373 images.
- **Mitigation:** Weighted Cross-Entropy Loss and class-aware oversampling/augmentation during training.
- **Limitation:** Weighting and sampling do not create new biological diversity; minority classes remain prone to overfitting and must be tracked via per-class F1-score.

---

## 4. Dataset Verification, Discrepancies & Splitting Strategy

### PlantVillage (Training, Validation & In-Domain Testing)
- **Source:** `https://huggingface.co/datasets/mohanty/PlantVillage` (Color configuration; Mohanty et al., 2016)
- **Licence:** **CC BY-SA 3.0** (Attribution + ShareAlike required)
- **Count Discrepancy:** The dataset description reports **54,306** images, whereas the verified Hugging Face split totals give **43,596 (train) + 10,709 (test) = 54,305** images. We do not speculate on the 1-image difference; at Hour 1, we will record the immutable Hugging Face commit SHA (`revision`) and log exact per-class train/val/test counts from actual metadata.
- **Splitting & Leakage Prevention:**
  - Retain the published **80/20 train/test split**, which preserves physical leaf grouping via `leaf_id`.
  - Carve a **15% validation subset** from the training split while preserving `leaf_id` grouping (never split individual images randomly).
  - Apply data augmentation strictly on-the-fly during training.

### PlantDoc (Exploratory External Field-Image Evaluation Only)
- **Primary Source:** `https://github.com/pratikkayal/PlantDoc-Dataset` (*Cropped-PlantDoc* classification variant, **CC BY 4.0**). Distinct from `Project-AgML/plant_doc_classification` (2,569 images, 28 classes, CC BY-SA 4.0), which is not used interchangeably.
- **Count Discrepancy:** The paper reports **2,598** images, while inspected repository folders contain **2,578** files (**2,342 training files** and **236 testing files**). We do not attribute this discrepancy to an unverified cause.
- **Leakage & Contamination Protocol:** At Hour 1, check for duplicate images across `train/` and `test/` using perceptual/MD5 hashing. Exclude contaminated duplicates and conflicting-label overlaps from quantitative evaluation. Because `test/` averages only ~8–9 images per class across 27 classes, PlantDoc is retained strictly as an **exploratory external evaluation dataset**.

### Audited PlantVillage → Original PlantDoc Mapping Table
| PlantVillage Class | Original PlantDoc Label | Mapping Decision | Usable for Exploratory Eval? |
| :--- | :--- | :--- | :--- |
| `Tomato___Bacterial_spot` | `Tomato leaf bacterial spot` | **Match** | **Yes** (check H1 `test/` count) |
| `Tomato___Early_blight` | `Tomato Early blight leaf` | **Match** | **Yes** |
| `Tomato___Late_blight` | `Tomato leaf late blight` | **Match** | **Yes** |
| `Tomato___Leaf_Mold` | `Tomato mold leaf` | **Match** | **Yes** |
| `Tomato___Septoria_leaf_spot` | `Tomato Septoria leaf spot` | **Match** | **Yes** |
| `Tomato___Tomato_mosaic_virus` | `Tomato leaf mosaic virus` | **Match** | **Yes** |
| `Potato___Early_blight` | `Potato leaf early blight` | **Match** | **Yes** |
| `Potato___Late_blight` | `Potato leaf late blight` | **Match** | **Yes** |
| `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | `Tomato leaf yellow virus` | **Uncertain** (omits "Curl") | **No (Exclude)** |
| `Tomato___healthy`, `Potato___healthy`, `Pepper,_bell___healthy` | `Tomato leaf`, `Potato leaf`, `Bell_pepper leaf` | **Uncertain** (generic leaf ≠ healthy) | **No (Exclude)** |
| `Pepper,_bell___Bacterial_spot` | `Bell_pepper leaf spot` | **Uncertain** (broader label) | **No (Exclude)** |
| `Tomato___Spider_mites...`, `Target_Spot` | *None / Negligible* | **No Match** | **No (Exclude)** |

---

## 5. Disease-Wise Agricultural Guidance References

We **do not** invent recommendations, pesticide dosages, or chemical treatment schedules, and we **do not** present chilli-specific advisories as Bell Pepper recommendations.

| Crop & Condition | Exact Publication / Page Title | Institution | Direct URL | Supported Symptoms | Verified Preventive Guidance | Crop Applicability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Tomato – Early Blight** | *Crop Protection :: Diseases of Tomato* | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html | Brown-to-black spots with concentric "bull's-eye" rings on older leaves; yellow halo. | Remove & destroy infected debris; crop rotation; disease-free seed. | **Exact (Tomato)** |
| **Tomato – Late Blight** | *Crop Protection :: Diseases of Tomato* | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html | Water-soaked dark blotches on leaves/stems; white growth under humid conditions. | Resistant varieties (e.g., ICAR-IIHR *Arka Abhed*); avoid overhead watering; sanitation. | **Exact (Tomato)** |
| **Tomato – Septoria Leaf Spot** | *Crop Protection :: Diseases of Tomato* | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html | Small circular spots with dark borders and grey-white centers on lower leaves. | Remove solanaceous weeds & infected crop debris; crop rotation. | **Exact (Tomato)** |
| **Tomato – Bacterial Leaf Spot** | *Crop Protection :: Diseases of Tomato* | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html | Small water-soaked dark leaf spots; raised scabby spots on green fruit. | Disease-free certified seeds; avoid handling wet plants; 2–3 yr non-solanaceous rotation. | **Exact (Tomato)** |
| **Tomato – Mosaic Virus** | *Crop Protection :: Diseases of Tomato* | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html | Light and dark green mottling (mosaic) and leaf distortion. | Disease-free seeds; sanitize tools/hands; rogue infected plants. | **Exact (Tomato)** |
| **Tomato – Yellow Leaf Curl Virus** | *Crop Protection :: Diseases of Tomato* | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html | Severe stunting, upward curling and yellowing of leaf margins. | Insect-proof nursery nets; yellow sticky traps for whitefly vectors; rogue early-infected plants. | **Exact (Tomato)** |
| **Tomato – Red Spider Mites** *(Pest)* | *Crop Protection :: Insect Pests of Tomato* (General IPM) | TNAU Agritech Portal | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop_insect_veg_tomato.html | Chlorotic stippling, bronzing, fine webbing on leaf undersides during hot/dry weather. | Avoid water stress via regular irrigation; remove solanaceous weed hosts; **KVK referral** for acaricide thresholds. | **Partial (Tomato IPM; specific mite sheet via KVK)** |
| **Tomato – Leaf Mold** | *No verified TNAU/ICAR disease-specific page located* | Local KVK Referral | https://kvk.icar.gov.in/ | Pale yellow upper leaf spots with olive-brown mold underneath *(dataset-observed)*. | General IDM: increase plant spacing/ventilation, reduce humidity; **refer to local KVK**. | **Limitation Marked** |
| **Tomato – Target Spot** | *No verified TNAU/ICAR disease-specific page located* | Local KVK Referral | https://kvk.icar.gov.in/ | Necrotic spots with concentric rings *(dataset-observed)*. | General IDM: field sanitation, debris removal; **refer to local KVK**. | **Limitation Marked** |
| **Potato – Early Blight** | *Crop Protection :: Diseases of Potato* | TNAU Agritech Portal & ICAR-CPRI | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_potato.html | Small dark brown spots with concentric target-board rings on older leaves. | Certified disease-free seed tubers; crop rotation; remove collateral hosts. | **Exact (Potato)** |
| **Potato – Late Blight** | *Crop Protection :: Diseases of Potato* | TNAU Agritech Portal & ICAR-CPRI | https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_potato.html | Water-soaked marginal leaf lesions with white downy growth beneath; rapid blighting. | Certified tubers; ridge/furrow drainage; haulm cutting before harvest; KVK weather advisories. | **Exact (Potato)** |
| **Bell Pepper – Bacterial Spot** | *No verified Bell Pepper-specific Indian extension page located (TNAU `veg_chillies.html` applies to Chilli)* | Local KVK Referral | https://kvk.icar.gov.in/ | Water-soaked dark leaf spots *(dataset-observed)*. | General IDM: certified seed, avoid overhead irrigation, non-solanaceous rotation; **refer to local KVK**. | **Limitation Marked (Chilli source not substituted)** |
| **Healthy Classes (Tomato, Potato, Bell Pepper)** | *TNAU Crop Protection Portals* | TNAU / ICAR-CPRI | https://kvk.icar.gov.in/ | **Display:** *"No supported disease pattern detected. This does not guarantee that the plant is completely disease-free. The model only evaluates the supported classes."* | Continue clean seed/tuber practices, proper spacing, drainage, and routine scouting. | **Screening Disclaimer** |

### Proposed Static JSON Schema (`app/data/icar_guidance.json` — Not Created Yet)
```json
{
  "Tomato___Late_blight": {
    "crop": "Tomato",
    "condition_name": "Late Blight",
    "condition_type": "disease",
    "is_healthy": false,
    "screening_disclaimer": "Preliminary ML screening result only, not a confirmed diagnosis.",
    "symptoms": ["Water-soaked dark blotches on leaves", "White growth on leaf undersides in humid weather"],
    "preventive_measures": ["Plant resistant varieties where available", "Avoid overhead irrigation", "Remove and destroy infected debris"],
    "source_title": "Crop Protection :: Diseases of Tomato",
    "source_institution": "TNAU Agritech Portal",
    "source_url": "https://agritech.tnau.ac.in/crop_protection/crop_prot_crop%20diseases_veg_tomato.html",
    "applicability_note": "Exact match for Tomato.",
    "requires_kvk_referral": true
  }
}
```

---

## 6. Model Selection, Training Decision Tree & Evaluation

- **Primary:** **MobileNetV2** (~2.2M params, ~9 MB) | **Alternative:** **MobileNetV3-Small** (~2.5M params) | **Fallback:** **Custom 5-Layer CNN** (~1.0M params)
- **H3 Pilot Decision Tree:**
  1. **Path A (ImageNet weights permitted + GPU sufficient):** Fine-tune **MobileNetV2** strictly during the event.
  2. **Path B (Pretrained weights prohibited):** Train **Custom 5-Layer CNN** from scratch.
  3. **No-GPU Contingency (H3 Benchmark):** Run a 2-epoch pilot on 10% of data. If CPU training is too slow for 15 classes, activate the **6-Class Reduced Scope** (`Tomato___Early_blight`, `Tomato___Late_blight`, `Tomato___healthy`, `Potato___Early_blight`, `Potato___Late_blight`, `Potato___healthy`), retaining high-impact classes with direct TNAU/ICAR coverage. We **do not** guarantee high accuracy for CPU-trained models.
- **Evaluation:** Report PlantVillage in-domain metrics (Accuracy, Precision, Recall, Macro F1, per-class F1, Confusion Matrix, CPU latency) **separately** from PlantDoc exploratory evaluation and the 7-case rejection test matrix.

---

## 7. Image Validation, Uncertainty & `crop_hint` Behaviour

### 5-State Uncertainty Framework
1. **Invalid Image:** Fails magic bytes (JPG/PNG) or > 10 MB → HTTP `400` / `413`.
2. **Poor-Quality Image:** Fails `128×128` min resolution, Laplacian blur, brightness, or contrast (thresholds calibrated in Phase 2) → `rejected_quality`.
3. **Low-Confidence Classification:** `max(softmax) < T` (provisional `T = 0.65`, calibrated on validation set) → `low_confidence` + KVK referral.
4. **Unsupported or Unknown Input:** *Brightness, blur, and softmax thresholds do not identify leaves or reliably detect OOD images.* Documented honestly as a system limitation.
5. **Valid Supported Prediction:** Passes quality + `max(softmax) >= T`.

### Exact `crop_hint` Behaviour
- `crop_hint` (`Tomato` | `Potato` | `Bell Pepper`, optional) **never overrides** model evidence or forces a prediction into the selected crop.
- If the model's top prediction belongs to a *different* crop than `crop_hint` (and passes confidence `T`), the API still reports the model's actual prediction **plus** a `crop_mismatch_warning: true` flag asking the user to verify the uploaded leaf and selected crop.

---

## 8. Complete System Architecture, Directory Trees & API

### Mermaid Architecture Flowchart
```mermaid
flowchart TD
    U["User"] --> FE["React + Vite Frontend"]
    FE --> UP["Image Upload & Optional Crop Hint"]
    UP -->|"POST /api/analyze"| API["FastAPI Backend"]
    API --> VAL["Image Validation\n(Magic Bytes, Size, Min Dim, Blur, Brightness, Contrast)"]
    VAL -->|"Invalid File / Too Large"| HTTPERR["HTTP 400 / 413 Error"]
    VAL -->|"Poor Quality"| QUAL["200 OK: rejected_quality\n(Retake Guidance)"]
    VAL -->|"Pass"| PREP["Image Preprocessing\n(RGB 224x224, Normalize)"]
    PREP --> ML["PyTorch Classification Model\n(MobileNetV2 or Custom CNN)"]
    ML --> PROC["Prediction Processing &\nUncertainty Handling"]
    PROC -->|"Confidence < T"| LOW["200 OK: low_confidence\n(KVK Expert Referral)"]
    PROC -->|"Confidence >= T"| GUIDE["Agricultural Guidance Lookup\n(Static JSON + Crop Mismatch Check)"]
    GUIDE --> RES["Results Display\n(Prediction, Disclaimer, Symptoms, Sources)"]
    PROC -.->|"Optional"| GCAM["Grad-CAM Overlay"]
    GCAM -.-> RES
    GUIDE -.->|"Optional"| DB[("SQLite History DB")]
```

### Proposed Backend & Frontend Structure (Documentation Only)
- **`backend/`**: `app/main.py`, `app/core/config.py`, `app/api/routes.py`, `app/services/{image_validator,preprocessing,ml_inference,uncertainty,guidance_service,gradcam}.py`, `app/db/database.py`, `app/data/icar_guidance.json`, `models/`, `tests/`, `requirements.txt`.
- **`frontend/src/`**: `pages/{HomePage,AnalyzePage,ResultsPage,AboutPage,HistoryPage,AnalyticsPage}.tsx`, `components/{UploadZone,ImagePreview,CropSelector,QualityWarning,LoadingState,PredictionResult,ConfidenceIndicator,DiseaseInfo,GuidanceDisplay,SourceReferences,LimitationsBanner,GradCamViewer}.tsx`, `services/api.ts`.

### Complete API Specification
1. **`GET /api/health`**
   - Reports actual runtime state:
     - Model loaded (`200 OK`): `{"status": "ok", "model_loaded": true, "model_path": "models/leaflens.pth"}`
     - Model missing/failed (`503 Service Unavailable`): `{"status": "degraded", "model_loaded": false, "detail": "Model weights not loaded."}`
2. **`POST /api/analyze`** (`multipart/form-data`: `file` [JPG/JPEG/PNG ≤ 10 MB], optional `crop_hint`)
   - **Successful Classification (`200 OK`):** `{"status": "success", "crop": "Tomato", "condition_name": "Late Blight", "condition_type": "disease", "is_healthy": false, "confidence": 0.89, "crop_mismatch_warning": false, "disclaimer": "Preliminary screening only, not a confirmed diagnosis.", "symptoms": [...], "preventive_measures": [...], "source_title": "...", "source_url": "...", "requires_kvk_referral": true, "gradcam_base64": null}`
   - **Healthy Classification (`200 OK`):** `{"status": "success", "crop": "Tomato", "condition_name": "Healthy", "condition_type": "healthy", "is_healthy": true, "confidence": 0.91, "message": "No supported disease pattern detected. This does not guarantee that the plant is completely disease-free. The model only evaluates the supported classes.", ...}`
   - **Poor Image Quality (`200 OK`):** `{"status": "rejected_quality", "reason": "blurry", "message": "Image appears too blurry for reliable screening.", "retake_tips": ["Hold camera steady", "Ensure bright daylight"]}`
   - **Low-Confidence Classification (`200 OK`):** `{"status": "low_confidence", "confidence": 0.48, "message": "Unable to confidently identify this plant condition. Please upload a clearer image or consult an agricultural expert.", "kvk_url": "https://kvk.icar.gov.in/"}`
   - **Invalid Image (`400 Bad Request`):** `{"detail": "Unsupported or corrupted image file. Upload JPG, JPEG, or PNG."}`
   - **File Too Large (`413 Payload Too Large`):** `{"detail": "File exceeds 10 MB limit."}`
   - **Model Unavailable (`503 Service Unavailable`):** `{"detail": "Inference service unavailable: model not loaded."}`
   - **Internal Processing Error (`500 Internal Server Error`):** `{"detail": "Unexpected error during image analysis."}`

---

## 9. Frontend Interaction Specifications

- **Upload & Replacement:** Drag-and-drop or file button; clear "Replace Image" action before/after analysis.
- **Preview & Crop Selection:** Immediate client-side preview + optional crop selector (`Not specified` / `Tomato` / `Potato` / `Bell Pepper`) with clear note that only these 3 crops are supported.
- **Validation Warnings & Loading State:** Clear inline banner for invalid/oversized files or `rejected_quality` retake tips; non-blocking spinner/skeleton during inference.
- **Results Page:** Explicitly labels output as *"Preliminary AI Screening Prediction — Not a Confirmed Diagnosis"*, displays confidence as a tiered certainty indicator (not proof of accuracy), separates symptoms, verified preventive guidance, clickable institutional source links, and a persistent KVK referral & limitations block.

---

## 10. Security, Reliability & Limitations

- Magic-byte verification (`\xff\xd8\xff` JPEG, `\x89PNG` PNG), 10 MB cap, safe in-memory Pillow/OpenCV decoding inside `try/except`, EXIF stripping, parameterized SQLite queries, zero PII storage, and graceful `503`/`500` handling.
- **Explicit Limitations:** Visually similar conditions can be confused; early asymptomatic stages may be missed; PlantVillage lab-to-field domain shift affects real farm photos; OOD/non-leaf photos cannot be reliably rejected by softmax alone.

---

## 11. Final 24-Hour Schedule & Feasibility Tiers

### Minimum Outcomes & Feasibility
Achieving H18 depends on timely dataset download and hardware availability:
- **Outcome A (Preferred 15-Class System):** Achievable if Path A (ImageNet backbone) + local GPU + fast dataset download are available.
- **Outcome B (Reduced-Scope 6-Class Model):** Activated at H3 if CPU-only training cannot finish 15 classes in time.
- **Outcome C (Last-Resort Demonstrable Fallback):** If dataset download or model training completely fails by H14, demonstrate the full end-to-end architecture (upload, OpenCV quality gatekeeper, API contract, guidance UI) using a minimal 2–3 class baseline trained on a small verified sample, honestly disclosing training constraints.

### Parallel Schedule & Team Allocation
| Phase | Hours | 4-Member Team | 3-Member Team |
| :--- | :--- | :--- | :--- |
| **Setup & Pilot** | H0–H3 | M1 (Data + H3 Pilot), M2 (API contract), M3 (UI init), M4 (Guidance JSON) | M1 (Data + Pilot), M2 (API), M3 (UI + JSON) |
| **Parallel Build** | H3–H14 | M1 (Train + Eval), M2 (FastAPI), M3 (React), M4 (Test suite) | M1 (Train + Eval), M2 (FastAPI), M3 (React) |
| **Integration** | H14–H18 | M2 + M3 + M4 (**H16 Cutoff:** drop Grad-CAM/History/Analytics if behind) | M2 + M3 |
| **QA & Pitch** | H18–H24 | H18–H21 7-Case QA Matrix; H21–H24 Official HACKKSHETRA PPT & Demo | All |

---

## 12. Hackathon Compliance Checklist & Organiser Questions

### Organiser Confirmation Needed Before Implementation
1. Are generic ImageNet-pretrained weights allowed?
2. Are raw public datasets allowed to be downloaded before the event?
3. Can Python/npm dependencies be installed beforehand?
4. Is venue internet available?
5. Are GPU-enabled systems available?
6. What are the restrictions on AI-assisted coding tools?

### Compliance Checklist
- [x] Software-only (no Arduino, Raspberry Pi, sensors, or IoT).
- [x] Zero pre-built prototype, zero pre-trained disease weights, zero code/data created during planning.
- [x] Official HACKKSHETRA PPT template prioritised when provided.
