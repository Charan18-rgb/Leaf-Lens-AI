# LeafLens AI – Implementation Freeze & HACKKSHETRA 3.0 Compliance Audit

**Audit Date:** 2026-12-04  
**Workspace Audited:** `D:\HackKshetra3.0` (Read-only inspection; zero files modified, renamed, or deleted)  
**Project:** LeafLens AI – Intelligent Plant Disease Identification and Agricultural Assistance System  
**Hackathon:** HACKKSHETRA 3.0 (VVCE, Mysuru — 24-Hour Offline Hackathon)  
**Audit Status:** **DEVELOPMENT FROZEN — AWAITING ORGANISER CLARIFICATION**

---

## 1. Current Workspace Inventory

Git status check: `D:\HackKshetra3.0` is **not** a Git repository (`fatal: not a git repository`). No commits or remote pushes exist.

Every file currently in the workspace is classified honestly below:

### A. Planning Documentation
- `LEAFLENS_HACKKSHETRA_PLAN.md` (25,006 bytes) — Revision 5 architecture, dataset, and execution blueprint.
- `LEAFLENS_REVISION_CHANGELOG.md` (3,257 bytes), `LEAFLENS_REVISION_3_CHANGELOG.md` (1,677 bytes), `LEAFLENS_REVISION_5_CHANGELOG.md` (2,184 bytes), `LEAFLENS_FINAL_CHANGELOG.md` (1,299 bytes).

### B. Generic Development Scaffolding
- `README.md` (2,216 bytes) — Setup and command reference.
- `backend/requirements.txt` (218 bytes) — Python dependency manifest.
- `backend/app/__init__.py`, `backend/app/api/__init__.py`, `backend/app/core/__init__.py`, `backend/app/db/__init__.py`, `backend/app/services/__init__.py`.
- `frontend/package.json` (581 bytes), `frontend/package-lock.json` (98,506 bytes), `frontend/tsconfig.json` (409 bytes), `frontend/vite.config.ts` (343 bytes), `frontend/index.html` (380 bytes), `frontend/src/index.css` (23 bytes), `frontend/src/main.tsx` (230 bytes).
- Installed `frontend/node_modules/` and compiled `frontend/dist/` (`index.html`, CSS, JS bundle).

### C. Project-Specific Application Implementation
*Explicitly classified as project-specific implementation, NOT generic boilerplate:*
- **Backend Application & Services:**
  - `backend/app/core/config.py` (1,340 bytes) — 15 PlantVillage class names, quality thresholds, 10 MB / `128×128` limits, `0.65` threshold.
  - `backend/app/data/icar_guidance.json` (15,912 bytes) — 15-class symptom & preventive guidance knowledge base with TNAU/ICAR/KVK links.
  - `backend/app/services/image_validator.py` (5,121 bytes) — Magic-byte check, EXIF stripping, Laplacian blur, brightness, contrast checks.
  - `backend/app/services/preprocessing.py` (850 bytes) — `224×224` resize & ImageNet normalization.
  - `backend/app/services/ml_inference.py` (5,369 bytes) — `CustomLeafCNN`, MobileNetV2/V3 builders, `ModelService`.
  - `backend/app/services/uncertainty.py` (2,387 bytes) — Softmax threshold rejection & `crop_hint` mismatch checking.
  - `backend/app/services/guidance_service.py` (1,701 bytes) — JSON guidance lookup & KVK fallback.
  - `backend/app/services/gradcam.py` (2,629 bytes) — Optional Grad-CAM overlay generator.
  - `backend/app/db/database.py` (4,536 bytes) — SQLite history & analytics schema/queries.
  - `backend/app/api/routes.py` (7,023 bytes) — `/api/health`, `/api/analyze`, `/api/history`, `/api/analytics`.
  - `backend/app/main.py` (1,624 bytes) — FastAPI lifecycle & CORS setup.
  - `backend/leaflens_history.db` (12,288 bytes) — Empty SQLite schema created when `app` was imported during `pytest`.
- **Frontend Application (`frontend/src/`):**
  - `App.tsx`, `services/api.ts`.
  - Components: `UploadZone.tsx`, `ImagePreview.tsx`, `CropSelector.tsx`, `QualityWarning.tsx`, `LoadingState.tsx`, `PredictionResult.tsx`, `ConfidenceIndicator.tsx`, `GuidanceDisplay.tsx`, `GradCamViewer.tsx`, `LimitationsBanner.tsx`.
  - Pages: `HomePage.tsx`, `AnalyzePage.tsx`, `ResultsPage.tsx`, `HistoryPage.tsx`, `AnalyticsPage.tsx`, `AboutPage.tsx`.

### D. Machine Learning Pipeline Code
- `ml/prepare_datasets.py` (7,727 bytes) — PlantVillage HF export (`leaf_id` split) & Original PlantDoc MD5 duplicate audit.
- `ml/train.py` (6,938 bytes) — Path A (MobileNetV2/V3) & Path B (`CustomLeafCNN`) training loop, pilot mode, class-weighted loss.
- `ml/evaluate.py` (4,804 bytes) — PlantVillage in-domain & PlantDoc exploratory evaluation script.

### E. Tested Software Functionality
- `backend/tests/test_api.py` (7,063 bytes) — 8 FastAPI `TestClient` tests using synthetic PNGs and a deterministic zero-initialized/biased dummy `CustomLeafCNN` checkpoint.
- TypeScript + Vite production build (`tsc -b && vite build`).
- Python bytecode compilation (`py_compile`) of `ml/*.py`.

### F. Untested Software Functionality
- Real-image inference on actual plant leaves (Tomato, Potato, Bell Pepper).
- Calibration of blur/brightness/contrast and softmax thresholds on real PlantVillage/PlantDoc images.
- Live browser end-to-end flow (`React UI → FastAPI → PyTorch → SQLite`).
- Execution of `ml/prepare_datasets.py`, `ml/train.py`, and `ml/evaluate.py` against real downloaded datasets.

### G. Actual Trained Model or Dataset Assets
- **Trained `.pth` model checkpoint:** **NONE** (`backend/models/` does not exist).
- **PlantVillage dataset:** **NOT DOWNLOADED** (`data/` does not exist).
- **PlantDoc dataset:** **NOT DOWNLOADED** (`data/` does not exist).

---

## 2. Exact Components Already Implemented

- Complete FastAPI backend with image validation, uncertainty/mismatch logic, guidance lookup, Grad-CAM hook, and SQLite schema.
- Complete React + Vite + Tailwind CSS multi-page frontend matching the backend API contract.
- Complete ML dataset-prep, training, and evaluation scripts (unexecuted).
- 8 API/unit tests using synthetic inputs and a dummy checkpoint.

---

## 3. Verification Results (Honest Distinction)

The previously observed toolchain facts remain accurate and unmodified:

| Check | Result Observed | What It Proves vs. What It Does NOT Prove |
| :--- | :--- | :--- |
| **Syntax Verification** (`py_compile` on `ml/*.py`) | Exited `0` | Proves valid Python syntax only; does **not** prove dataset download or training works end-to-end. |
| **Frontend Build** (`tsc -b && vite build`) | Exited `0` (`dist/` built) | Proves TypeScript types and Vite bundling compile; does **not** prove live UI ↔ API integration. |
| **Backend API Tests** (`pytest -v` on `test_api.py`) | 8 passed in 6.36s | Tests HTTP status codes (`200`, `400`, `413`, `503`), quality gatekeeping, and response schema using **synthetic images and a dummy model**. Does **not** demonstrate real plant disease classification. |
| **PyTorch Environment** | `2.12.0+cpu` (`cuda: False`) | CPU-only PyTorch installed; no GPU acceleration available on this machine. |
| **Real ML Inference / Model Evaluation / E2E** | **Not performed** | No trained weights exist; no datasets are downloaded; no disease classification accuracy has been measured. |

---

## 4. Missing ML Functionality

1. Neither **PlantVillage** nor **PlantDoc** is downloaded or verified on disk.
2. No `leaf_id` split manifest or PlantDoc duplicate-hash audit has been executed.
3. No H3 pilot benchmark, model training, or threshold calibration has run.
4. No `backend/models/leaflens_model.pth` checkpoint exists.
5. No confusion matrix, Macro F1-score, or exploratory PlantDoc metrics exist.

---

## 5. Pre-Built-Prototype Compliance Assessment

**Hackathon Rule:** *"Teams with pre-built prototypes will be disqualified."*

| Component | Risk Classification | Rationale |
| :--- | :--- | :--- |
| `LEAFLENS_HACKKSHETRA_PLAN.md` & Changelogs | **Clearly documentation/planning** | Architecture, research, and task planning only. |
| `requirements.txt`, `package.json`, `vite.config.ts`, `tsconfig.json` | **Potentially permitted preparation** | Standard empty framework configuration manifests. |
| `ml/prepare_datasets.py`, `ml/train.py`, `ml/evaluate.py` | **Requires organiser clarification** | Unexecuted pipeline code written pre-event; no dataset or weights exist yet. |
| **FastAPI Backend (`routes.py`, `image_validator.py`, `ml_inference.py`, `icar_guidance.json`)** | **Potentially prohibited pre-built implementation** | Working, project-specific backend API and guidance database already written and tested. |
| **React Frontend (6 pages, 10 components, `api.ts`)** | **Potentially prohibited pre-built implementation** | Complete, project-specific UI pages and result views already built prior to the event. |
| **Overall Current Workspace** | **High Disqualification Risk if Submitted As-Is Without Permission** | Even though no ML model is trained yet, having a working React + FastAPI application pre-written before a 24-hour hackathon can reasonably be judged as a **pre-built software prototype**. |

---

## 6. Organiser Clarification Questions

1. Does the prohibition on pre-built prototypes also prohibit project-specific frontend and backend source code written before the event?
2. Are generic pretrained ImageNet backbones permitted (with all plant-disease fine-tuning performed during the 24 hours)?
3. Are ML training and evaluation scripts permitted before the event when dataset download and training happen strictly during the event?
4. Are AI-assisted coding tools permitted during preparation and during the 24-hour competition?
5. If pre-written project scaffolding is not permitted, must the team create a completely new repository/project from scratch during the 24-hour event?

---

## 7. Ready-to-Send Organiser Clarification Message (For User Review Only)

> **Subject:** Rule Clarification Request – Pre-Event Preparation vs. Pre-Built Prototypes (HACKKSHETRA 3.0)
>
> Dear HACKKSHETRA 3.0 Organising Committee,
>
> Our team is planning to build **LeafLens AI** (a software-only plant leaf screening web application) for HACKKSHETRA 3.0 at VVCE, Mysuru, and we want to ensure 100% compliance with the rule prohibiting pre-built prototypes.
>
> To be completely transparent about our current workspace before the event begins:
> - We have created initial **FastAPI backend scaffolding** (API routes, image quality validation, guidance JSON structure) and **React/Vite frontend scaffolding** (upload, preview, and result views).
> - We have written **ML dataset-preparation, training, and evaluation scripts** and executed basic software/API unit tests using synthetic dummy inputs.
> - **However, no project dataset has been downloaded, no plant-disease model has been trained, no trained model checkpoint exists, and no real-image disease classification has been demonstrated.**
>
> Could you please clarify the following before the hackathon starts?
> 1. Does the prohibition on pre-built prototypes also disallow project-specific frontend and backend code written prior to the event (even without a trained model)?
> 2. Are generic pretrained ImageNet backbones (e.g., MobileNetV2) permitted if all disease-specific training occurs strictly during the 24 hours?
> 3. Are pre-written ML training/evaluation scripts permitted if dataset download and training happen only during the event?
> 4. Are AI-assisted coding tools permitted during pre-event planning and/or during the 24-hour hackathon?
> 5. If existing scaffolding is not permitted, should we discard it and build a completely fresh project from scratch inside the 24-hour window?
>
> Thank you for your time and guidance.
>
> Warm regards,  
> Team LeafLens AI

---

## 8. Two Possible Development Paths (Do Not Execute Either Yet)

### PATH A: Organisers Explicitly Permit Existing Scaffolding
- **Retainable (if permitted):** Existing `backend/`, `frontend/`, `ml/`, and `icar_guidance.json` scaffolding.
- **Must Occur During the 24-Hour Event:**
  1. Download PlantVillage (`mohanty/PlantVillage`) and Original PlantDoc (`pratikkayal/PlantDoc-Dataset`).
  2. Run H3 CPU/GPU pilot benchmark (`--pilot`) and select 15-class vs. 6-class reduced scope.
  3. Train the real model (`leaflens_model.pth`), calibrate quality/confidence thresholds, and run `evaluate.py`.
  4. Connect live frontend ↔ backend with real leaf images and prepare the official HACKKSHETRA PPT.

### PATH B: Organisers Prohibit Pre-Built Project Code (Clean-Start Strategy)
- **Preserve Existing Workspace Untouched** (do not delete or conceal it); start the competition in a **brand-new empty directory** (e.g., `D:\HackKshetra3.0_CleanStart\`) created at Hour 0 of the hackathon.
- **Strict 24-Hour Clean-Start Priority Order:**
  1. **H0–H3 (Dataset Preparation):** Download PlantVillage & PlantDoc, verify `leaf_id` splits, run 2-epoch pilot benchmark.
  2. **H3–H10 (Train Real Classifier):** Train MobileNetV2 (or 6-class reduced scope / Custom CNN depending on CPU/GPU & Path A/B rule) and export `model.pth` + evaluation metrics.
  3. **H4–H12 (Minimal FastAPI Inference — Parallel):** Build clean `/api/health`, `/api/analyze` (magic bytes, blur/brightness check, inference, confidence threshold, guidance lookup).
  4. **H4–H14 (Minimal React Upload & Result UI — Parallel):** Single-flow Upload → Preview → Screening Result + Disclaimer + Guidance (omit History, Analytics, and Grad-CAM unless finished early).
  5. **H14–H21 (Integration & QA):** End-to-end testing with real PlantVillage/PlantDoc and non-leaf test photos; **H21–H24** official PPT & demo.

---

## 9. Final Recommendation

1. **Keep the freeze in place**—do not add features, train models, or download datasets until organisers reply.
2. **Send the organiser clarification message** above immediately.
3. **Expect Path B (Clean-Start) to be the safer default** if organisers enforce a strict "no pre-written project code" interpretation at the hackathon, since `D:\HackKshetra3.0` already contains full application logic and UI components.
