# LeafLens AI – Final Technical & Model Audit Report

**Audit Date:** 2026-12-04  
**Model Audited:** `backend/models/leaflens_model.pth` (`mobilenet_v2`, `224×224`, 15 classes; **unchanged during audit**)  
**Hardware:** NVIDIA GeForce RTX 4050 Laptop GPU (6,141 MiB VRAM, CUDA 12.6) & CPU (`torch 2.14.1+cu126`)  
**Audit Scope:** Read-only empirical inspection of confusion matrix, data leakage, confidence calibration, single-image/API latency, all 65 PlantDoc samples, Grad-CAM outputs, and end-to-end application behavior.

---

## 1. Complete Per-Class Metrics (PlantVillage Test Split: 4,496 Images)

Overall PlantVillage Test Metrics: **Accuracy = `0.9840`**, **Macro Precision = `0.9820`**, **Macro Recall = `0.9851`**, **Macro F1 = `0.9835`**.

| # | Class Name | Support | Precision | Recall | F1-Score | Correct | Incorrect | FN Rate |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | `Pepper,_bell___Bacterial_spot` | 166 | 1.0000 | 0.9819 | 0.9909 | 163 | 3 | 1.81% |
| 1 | `Pepper,_bell___healthy` | 283 | 0.9930 | 0.9965 | 0.9947 | 282 | 1 | 0.35% |
| 2 | `Potato___Early_blight` | 164 | 0.9939 | 0.9878 | 0.9908 | 162 | 2 | 1.22% |
| 3 | `Potato___Late_blight` | 212 | 0.9630 | 0.9811 | 0.9720 | 208 | 4 | 1.89% |
| 4 | `Potato___healthy` | 32 | 1.0000 | 1.0000 | 1.0000 | 32 | 0 | 0.00% |
| 5 | `Tomato___Bacterial_spot` | 436 | 0.9818 | 0.9885 | 0.9851 | 431 | 5 | 1.15% |
| 6 | `Tomato___Early_blight` | 215 | 0.9758 | 0.9395 | 0.9573 | 202 | 13 | **6.05%** |
| 7 | `Tomato___Late_blight` | 375 | 0.9759 | 0.9707 | 0.9733 | 364 | 11 | 2.93% |
| 8 | `Tomato___Leaf_Mold` | 172 | 0.9771 | 0.9942 | 0.9856 | 171 | 1 | 0.58% |
| 9 | `Tomato___Septoria_leaf_spot` | 337 | 0.9765 | 0.9852 | 0.9808 | 332 | 5 | 1.48% |
| 10 | `Tomato___Spider_mites Two-spotted_spider_mite` | 320 | 0.9550 | 0.9938 | 0.9740 | 318 | 2 | 0.63% |
| 11 | `Tomato___Target_Spot` | 288 | 0.9689 | 0.9722 | 0.9705 | 280 | 8 | 2.78% |
| 12 | `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | 1,100 | 0.9991 | 0.9845 | 0.9918 | 1,083 | 17 | 1.55% |
| 13 | `Tomato___Tomato_mosaic_virus` | 66 | 0.9706 | 1.0000 | 0.9851 | 66 | 0 | 0.00% |
| 14 | `Tomato___healthy` | 330 | 1.0000 | 1.0000 | 1.0000 | 330 | 0 | 0.00% |

---

## 2. Confusion Matrix Analysis

Inspected from [ml/confusion_matrix.png](file:///d:/HackKshetra3.0/ml/confusion_matrix.png) and [ml/evaluation_report.json](file:///d:/HackKshetra3.0/ml/evaluation_report.json):

- **Three Best-Performing Classes (by F1-Score):**
  1. `Tomato___healthy`: **F1 = `1.0000`** (`330/330` correct)
  2. `Potato___healthy`: **F1 = `1.0000`** (`32/32` correct; note small test support of 32)
  3. `Pepper,_bell___healthy`: **F1 = `0.9947`** (`282/283` correct)
- **Three Weakest Classes (by F1-Score):**
  1. `Tomato___Early_blight`: **F1 = `0.9573`**, **Recall = `0.9395`** (`13/215` missed)
  2. `Tomato___Target_Spot`: **F1 = `0.9705`**, **Precision = `0.9689`** (`8/288` missed)
  3. `Potato___Late_blight`: **F1 = `0.9720`**, **Precision = `0.9630`** (`4/212` missed, plus 6 Tomato Late Blight samples misclassified into it)
- **Most Frequently Confused Pairs:**
  1. `Tomato___Tomato_Yellow_Leaf_Curl_Virus` → `Tomato___Bacterial_spot`: **7**
  2. `Tomato___Tomato_Yellow_Leaf_Curl_Virus` → `Tomato___Spider_mites Two-spotted_spider_mite`: **7**
  3. `Tomato___Late_blight` → `Potato___Late_blight`: **6** (plus **4** in the reverse direction: `Potato___Late_blight` → `Tomato___Late_blight`)
  4. `Tomato___Target_Spot` → `Tomato___Spider_mites Two-spotted_spider_mite`: **6**
  5. `Tomato___Early_blight` → `Tomato___Septoria_leaf_spot`: **5**
- **High False-Negative Rate Finding:**
  - `Tomato___Early_blight` has the highest false-negative rate at **`6.05%`** (`13/215` errors: 5 predicted as Septoria leaf spot, 3 as Late blight, 3 as Target spot, 1 as Potato Late blight, 1 as Bacterial spot).
- **Evidence-Based Improvement Recommendations (Future Work):**
  - Increase fine-tuning resolution or crop-aware multi-task head to separate `Tomato___Late_blight` vs. `Potato___Late_blight` (10 cross-crop blight confusions total).
  - Add targeted hard-negative/contrastive fine-tuning between concentric-ring / necrotic-spot tomato classes (`Early_blight`, `Septoria_leaf_spot`, `Target_Spot`).

---

## 3. Data Leakage Verification

Audited directly across `ml/prepare_datasets.py`, `data/plantvillage/`, `mohanty/PlantVillage` (`rev=9e97599868962bd0079b8db4b7f1efa9185fa1e7`), and `backend/models/leaflens_model.pth`:

1. **Class-Index Mapping Consistency:** `checkpoint["class_names"]` and `checkpoint["class_to_idx"]` match `backend/app/core/config.py:CLASS_NAMES` and `ImageFolder` alphabetical order **100%** (`checkpoint_class_names_match_config = true`).
2. **Train vs. Validation Isolation:**
   - Unique `leaf_id`s: `7,132` (train), `1,259` (val), `2,083` (test).
   - `leaf_id` overlap between `train` and `val`: **`0`**.
   - Exact MD5 file overlap between `train` and `val`: **`0`**.
   - Validation images were **never** used for training gradient updates (used solely for `val_acc` checkpoint selection).
3. **Published PlantVillage Train/Test Split Overlap Finding:**
   - Auditing `mohanty/PlantVillage`'s published `splits/color_train.txt` and `splits/color_test.txt` directly uncovered **`3` shared `leaf_id` / MD5 duplicates between `train` and `test`** and **`2` shared `leaf_id` / MD5 duplicates between `val` and `test`** (**`5` overlapping images total out of `4,496` test images, or `0.11%`**).
   - **Explanation:** Our `GroupShuffleSplit` preserved `leaf_id` cleanly between `train` and `val` (`0` overlap), while the `5` test overlaps originate inside the upstream published `color_train.txt` vs `color_test.txt` split files from `mohanty/PlantVillage`. Test images were never used in training, and the `0.11%` upstream overlap does not materially alter conclusions, though deduplicating upstream splits before export is recommended in future revisions.

---

## 4. Confidence Calibration & Threshold Audit

- **Origin of `0.65` Threshold:** The `0.65` softmax threshold in `backend/app/core/config.py` was **chosen provisionally prior to training and test evaluation** (during Planning Revisions 1–5), and subsequently checked against validation and test sweeps. It was **not** tuned on test results.
- **Validation Set Calibration (`n = 2,769`, untouched by gradients):**
  - **Accuracy:** `0.9809` | **Expected Calibration Error (ECE, 10 bins):** **`0.00475`** | **Multi-class Brier Score:** **`0.03228`**
  - At `threshold = 0.65` on validation: accepts **`98.34%`** of samples (`46` rejected) with **`98.60%`** accuracy on accepted predictions.
- **Test Set Calibration (`n = 4,496`):**
  - **Accuracy:** `0.9840` | **ECE (10 bins):** **`0.00544`** | **Brier Score:** **`0.02486`**
  - At `threshold = 0.65` on test: accepts **`98.31%`** (`76` rejected) with **`99.10%`** accepted accuracy.

### Validation Reliability Bins (`n = 2,769`)
| Confidence Bin | Count | Mean Confidence | Empirical Accuracy |
|---|---:|---:|---:|
| `0.0–0.3` | 0 | — | — |
| `0.3–0.4` | 1 | 0.3867 | 1.0000 |
| `0.4–0.5` | 10 | 0.4784 | 0.5000 |
| `0.5–0.6` | 24 | 0.5419 | 0.7500 |
| `0.6–0.7` | 26 | 0.6496 | 0.7308 |
| `0.7–0.8` | 48 | 0.7545 | 0.7292 |
| `0.8–0.9` | 58 | 0.8609 | 0.8276 |
| `0.9–1.0` | 2,602 | 0.9946 | 0.9954 |

- **Limitation:** Although ECE (`0.00475`) is very low **in-domain** on PlantVillage, calibration does **not** transfer to out-of-distribution inputs (demonstrated in Scenario 12 where random synthetic noise yielded `0.9478` softmax confidence).

---

## 5. Latency Audit (Single-Image Measurements with Warm-Ups)

The `0.321 ms/image` figure in `ml/evaluation_report.json` represents **batch-normalized GPU throughput** (`batch_size=32`), **not** real-time single-image application latency. Actual single-image measurements (with warm-up runs) are:

| Operation | Runs | Median (ms) | 95th Percentile (ms) | Mean (ms) |
|---|---:|---:|---:|---:|
| Image Preprocessing (`224×224` resize + normalize) | 50 | **1.372** | 1.561 | 1.382 |
| Single-Image CPU Model Inference | 50 | **22.566** | 27.913 | 22.862 |
| Single-Image GPU Model Inference (`cuda` + sync) | 50 | **10.254** | 14.016 | 10.062 |
| Grad-CAM Generation (`generate_gradcam_visuals`) | 30 | **109.545** | 443.241 | 150.846 |
| Complete FastAPI `POST /api/analyze` (no Grad-CAM) | 30 | **42.666** | 45.664 | 41.954 |
| Complete FastAPI `POST /api/analyze` (with Grad-CAM) | 30 | **175.384** | 387.501 | 212.607 |

---

## 6. PlantDoc Limitation & 65-Sample Audit

### Summary of Excluded PlantDoc `test/` Images (`238` total → `65` evaluated)
- **`11` Excluded as Exact MD5 Cross-Split Duplicates** (`train/` ↔ `test/`), including 7 in mapped Solanaceous folders (`backus-056-potato-blight.jpg`, `1421_0.jpeg_itok=FMtmgePj.jpg`, `5816740026_d42ef24413_Phytophthora-Infestans.jpg`, `irish-blight-symptoms-on-potato-leaves-atmf8b.jpg`, `tomato_V8.jpg`, `tylcv-seminar-1-638.jpg`, `early-blight-septoria-ls-fig-3.jpg`) + 4 in non-target crops.
- **`162` Excluded for Class Mismatch / Ambiguity:** Non-target crops (Apple, Blueberry, Cherry, Corn, Grape, Peach, Raspberry, Soyabean, Squash, Strawberry) plus ambiguous labels (`Tomato leaf` [8], `Bell_pepper leaf` [9], `Bell_pepper leaf spot` [9], `Tomato leaf yellow virus` [6]).

### Exploratory Results Across All 65 Evaluated Samples
**Overall:** **17 / 65 correct (`26.15%`)**, **Macro F1 = `0.1253`**.

#### Label Ambiguity Findings Observed in Filenames
- Inside `Potato leaf early blight`: `early-blight-or-target-spot-alternaria-solani-lesions-on-a-tomato-AXK6AY.jpg` depicts a **tomato** leaf, and `potato-blight-phytophthora-infestans-close-up-of-upper-surface-of-BMMRXC.jpg` is named after **Phytophthora infestans** (late blight).
- Inside `Tomato leaf bacterial spot`: `07.17.18-Common_Tomato_Diseases_Canker-258x300.jpg` (canker) and `tomato_bacterial-speck_01_zoom.jpg` (bacterial speck) are distinct diseases placed under bacterial spot.

<details>
<summary>Complete 65-Sample PlantDoc Prediction Table (Click to Expand)</summary>

| # | Filename | Original PlantDoc Label | Predicted Class | Conf | Correct |
|---:|---|---|---|---:|---|
| 1 | `3023.jpg` | `Potato leaf early blight` | `Tomato___Septoria_leaf_spot` | 0.4881 | No |
| 2 | `early-blight-alternaria-alternata-leaf-spotting-on-potato-leaf-X91XJE.jpg` | `Potato leaf early blight` | `Pepper,_bell___Bacterial_spot` | 0.9046 | No |
| 3 | `early-blight-or-target-spot-alternaria-solani-lesions-on-a-tomato-AXK6AY.jpg` | `Potato leaf early blight` | `Tomato___Septoria_leaf_spot` | 0.8013 | No *(label ambiguity: tomato)* |
| 4 | `earlyblightpotato.jpg` | `Potato leaf early blight` | `Potato___Late_blight` | 0.3078 | No |
| 5 | `potato-blight-phytophthora-infestans-close-up-of-upper-surface-of-BMMRXC.jpg` | `Potato leaf early blight` | `Pepper,_bell___Bacterial_spot` | 0.4395 | No *(label ambiguity: P. infestans)* |
| 6 | `potato-early-blight-alternaria-alternata-lesion-on-a-potato-leaf-a1w1em.jpg` | `Potato leaf early blight` | `Potato___Early_blight` | 0.7214 | **Yes** |
| 7 | `potatobd001.jpg` | `Potato leaf early blight` | `Pepper,_bell___Bacterial_spot` | 0.5355 | No |
| 8 | `20090710-lateblight.jpg` | `Potato leaf late blight` | `Tomato___Late_blight` | 0.9916 | No |
| 9 | `2540_600.jpg` | `Potato leaf late blight` | `Tomato___Late_blight` | 0.9705 | No |
| 10 | `B2750109-Late_blight_on_a_potato_plant-SPL.jpg` | `Potato leaf late blight` | `Tomato___Early_blight` | 0.2828 | No |
| 11 | `LateBlight04.jpg` | `Potato leaf late blight` | `Potato___Early_blight` | 0.6917 | No |
| 12 | `potato-late-blight.jpg` | `Potato leaf late blight` | `Tomato___Late_blight` | 0.9910 | No |
| 13 | `039b47d574bc4bb8a14259a1cd96a741.jpg` | `Tomato Early blight leaf` | `Tomato___Early_blight` | 0.7302 | **Yes** |
| 14 | `100983448.jpg` | `Tomato Early blight leaf` | `Tomato___Early_blight` | 0.9254 | **Yes** |
| 15 | `1234080-Early-Blight.jpg` | `Tomato Early blight leaf` | `Tomato___Early_blight` | 0.8906 | **Yes** |
| 16 | `bugs-and-blight-061.jpg` | `Tomato Early blight leaf` | `Tomato___Septoria_leaf_spot` | 0.4852 | No |
| 17 | `dscn3175.jpg` | `Tomato Early blight leaf` | `Tomato___Early_blight` | 0.9009 | **Yes** |
| 18 | `earlyblight21_.jpg` | `Tomato Early blight leaf` | `Pepper,_bell___Bacterial_spot` | 0.7159 | No |
| 19 | `early_blight1-150x150.jpg` | `Tomato Early blight leaf` | `Tomato___Early_blight` | 0.9976 | **Yes** |
| 20 | `Shoemaker_7068.JPG.jpg` | `Tomato Early blight leaf` | `Pepper,_bell___healthy` | 0.5144 | No |
| 21 | `tomato_early-blight_01_zoom.jpg` | `Tomato Early blight leaf` | `Tomato___Early_blight` | 0.9989 | **Yes** |
| 22 | `%2320+Bacterial+Spot+and+Speck.jpg` | `Tomato leaf bacterial spot` | `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | 0.3379 | No |
| 23 | `07.17.18-Common_Tomato_Diseases_Canker-258x300.jpg` | `Tomato leaf bacterial spot` | `Pepper,_bell___Bacterial_spot` | 0.6915 | No *(label ambiguity: canker)* |
| 24 | `bact-spot-fig-1.jpg` | `Tomato leaf bacterial spot` | `Tomato___Early_blight` | 0.7240 | No |
| 25 | `Bacterial_spots563.jpg` | `Tomato leaf bacterial spot` | `Tomato___Late_blight` | 0.5531 | No |
| 26 | `Tomato%2BBacterial%2BSpot%2Bon%2BLeaves.jpg` | `Tomato leaf bacterial spot` | `Tomato___Late_blight` | 0.8372 | No |
| 27 | `tomato_bacterial-speck_01_zoom.jpg` | `Tomato leaf bacterial spot` | `Tomato___Septoria_leaf_spot` | 0.9737 | No *(label ambiguity: speck)* |
| 28 | `Tom_Bact3.jpg` | `Tomato leaf bacterial spot` | `Tomato___Late_blight` | 0.9272 | No |
| 29 | `Tom_Bact7.jpg` | `Tomato leaf bacterial spot` | `Tomato___Septoria_leaf_spot` | 0.9230 | No |
| 30 | `110822-206-Tomato-blight.jpg` | `Tomato leaf late blight` | `Tomato___Late_blight` | 0.6068 | **Yes** |
| 31 | `18c.jpg` | `Tomato leaf late blight` | `Tomato___Late_blight` | 0.7163 | **Yes** |
| 32 | `636368370164094909-late-blight-15-.jpg` | `Tomato leaf late blight` | `Tomato___Late_blight` | 0.9746 | **Yes** |
| 33 | `70.jpg` | `Tomato leaf late blight` | `Tomato___Early_blight` | 0.5329 | No |
| 34 | `dsc_8148cs.jpg` | `Tomato leaf late blight` | `Tomato___Early_blight` | 0.9542 | No |
| 35 | `E%29Tomato-late-blight-foliar.jpg` | `Tomato leaf late blight` | `Tomato___Late_blight` | 0.9901 | **Yes** |
| 36 | `image.jpg` | `Tomato leaf late blight` | `Tomato___Early_blight` | 0.6868 | No |
| 37 | `IMG_5808.jpg` | `Tomato leaf late blight` | `Tomato___Late_blight` | 0.9069 | **Yes** |
| 38 | `LateBlt09_06.jpg` | `Tomato leaf late blight` | `Tomato___Early_blight` | 0.6061 | No |
| 39 | `late_blight_tomato_leaf_spore1x1200.jpg` | `Tomato leaf late blight` | `Tomato___Early_blight` | 0.8596 | No |
| 40 | `9511.img.jpg` | `Tomato leaf mosaic virus` | `Tomato___Early_blight` | 0.9829 | No |
| 41 | `D%29AlfMov.jpg` | `Tomato leaf mosaic virus` | `Tomato___Late_blight` | 0.5227 | No |
| 42 | `everystockphoto-21099455-l.jpg` | `Tomato leaf mosaic virus` | `Tomato___Septoria_leaf_spot` | 0.9499 | No |
| 43 | `ill-tomato-of-tomato-mosaic-virus-DBE17N.jpg` | `Tomato leaf mosaic virus` | `Tomato___Early_blight` | 0.9790 | No |
| 44 | `page_2.jpg` | `Tomato leaf mosaic virus` | `Tomato___Late_blight` | 0.4127 | No |
| 45 | `tmv-tomato-34.jpg` | `Tomato leaf mosaic virus` | `Tomato___Septoria_leaf_spot` | 0.8741 | No |
| 46 | `tmv-tomato-9.jpg` | `Tomato leaf mosaic virus` | `Tomato___Late_blight` | 0.9862 | No |
| 47 | `Tomato-Mosaic-1wdr2jx-300x225.jpg` | `Tomato leaf mosaic virus` | `Tomato___Late_blight` | 0.9937 | No |
| 48 | `tomato_virus_04_zoom.jpg` | `Tomato leaf mosaic virus` | `Tomato___Early_blight` | 0.9984 | No |
| 49 | `toma_TMV.jpg` | `Tomato leaf mosaic virus` | `Tomato___Early_blight` | 0.9215 | No |
| 50 | `49%20Leafmold%20Bottom.jpg` | `Tomato mold leaf` | `Tomato___Late_blight` | 0.4300 | No |
| 51 | `50%20Leafmold%20Top.jpg` | `Tomato mold leaf` | `Tomato___Septoria_leaf_spot` | 0.9155 | No |
| 52 | `BIGSD.jpg` | `Tomato mold leaf` | `Tomato___Early_blight` | 0.6454 | No |
| 53 | `black_leaf_mold_in_zina_tina.jpg` | `Tomato mold leaf` | `Tomato___Early_blight` | 0.9011 | No |
| 54 | `dscn6689.jpg` | `Tomato mold leaf` | `Tomato___Late_blight` | 0.7954 | No |
| 55 | `fungus-univ-of-minnesoeta.jpg` | `Tomato mold leaf` | `Tomato___Late_blight` | 0.8101 | No |
| 56 | `0.jpg` | `Tomato Septoria leaf spot` | `Tomato___Early_blight` | 0.8018 | No |
| 57 | `2septoria-tomato.jpg` | `Tomato Septoria leaf spot` | `Tomato___Septoria_leaf_spot` | 0.9683 | **Yes** |
| 58 | `2STEM.jpg` | `Tomato Septoria leaf spot` | `Tomato___Septoria_leaf_spot` | 0.8294 | **Yes** |
| 59 | `55830b60a7cf2.image.jpg` | `Tomato Septoria leaf spot` | `Tomato___Early_blight` | 0.9096 | No |
| 60 | `6134794031202304.jpeg.jpg` | `Tomato Septoria leaf spot` | `Tomato___Septoria_leaf_spot` | 0.9979 | **Yes** |
| 61 | `636227737977191231-septoria-leaf-spot-VT.jpg` | `Tomato Septoria leaf spot` | `Tomato___Early_blight` | 0.6139 | No |
| 62 | `6447731_orig.jpg` | `Tomato Septoria leaf spot` | `Tomato___Septoria_leaf_spot` | 0.9939 | **Yes** |
| 63 | `7-17-Photo3_Septoria-MARY.jpg` | `Tomato Septoria leaf spot` | `Tomato___Early_blight` | 0.9878 | No |
| 64 | `RARZ4.jpg` | `Tomato Septoria leaf spot` | `Tomato___Early_blight` | 0.9887 | No |
| 65 | `sept4disease-019.jpg` | `Tomato Septoria leaf spot` | `Tomato___Septoria_leaf_spot` | 0.8992 | **Yes** |

</details>

---

## 7. Grad-CAM Verification

Verified on `Tomato___Late_blight` (`256×256` input):
- **Output Dimensions:** `orig_size = [256, 256]`, `heatmap_size = [256, 256]`, `overlay_size = [256, 256]` (exact match).
- **Target Class:** `routes.py` explicitly passes `class_idx = model_service.class_names.index(predicted_class)` so the gradient backward pass targets the predicted class logit.
- **Visual Inspection:** The overlay places peak activation over the central necrotic leaf lesion rather than the uniform background, while remembering Grad-CAM shows neural activation patterns only and does not prove biological symptom reasoning.

---

## 8. Application Test Results (10 Core Scenarios)

| Scenario | Observed Result | Working Functionality vs. Known Limitation |
|---|---|---|
| Healthy image (`Tomato___healthy`) | `Tomato: Healthy`, `conf=0.9999`, `"No supported disease pattern detected..."` | **Working** (accurate + non-guarantee disclaimer) |
| Diseased image (`Tomato___Late_blight` sample) | `Tomato: Early Blight`, `conf=0.8523` | **Working pipeline**, illustrates real `Early_blight` vs `Late_blight` visual confusion on an individual sample |
| Blurry image | `rejected_quality` (`reason=blurry`) | **Working** pre-inference gatekeeper |
| Dark image | `rejected_quality` (`reason=too_dark`) | **Working** pre-inference gatekeeper |
| Invalid file | HTTP `400` (`magic-byte check`) | **Working** security validation |
| Oversized file (> 10 MB) | HTTP `413` | **Working** size guard |
| Unsupported crop (`Apple Scab Leaf`) | `low_confidence` (`conf=0.6005`) | **Known Limitation:** rejected here by threshold, but closed-set softmax cannot guarantee rejection for all unsupported crops |
| Random noise image | `status=success`, `conf=0.9478` | **Known Limitation:** proves softmax threshold cannot reliably reject synthetic/OOD inputs |
| Missing model checkpoint | HTTP `503` on `/api/health` & `/api/analyze` | **Working** degraded-state handling |
| Crop mismatch (`crop_hint=Potato`) | Predicts `Tomato`, sets `crop_mismatch_warning=True` | **Working** non-overriding mismatch alert |

---

## 9. Remaining Weaknesses

1. **Lab-to-Field Domain Gap:** `98.40%` on PlantVillage drops to `26.15%` exploratory accuracy on cluttered field images in PlantDoc.
2. **No Dedicated Leaf / OOD Detector:** Synthetic noise and some OOD photos can trigger high softmax confidence (`0.9478`).
3. **Upstream PlantVillage Split Overlap:** `5` test images (`0.11%`) share `leaf_id`/MD5 with `train`/`val` inside `mohanty/PlantVillage`'s published split files.
4. **Guidance Gaps:** `Tomato___Leaf_Mold`, `Tomato___Target_Spot`, and `Pepper,_bell___Bacterial_spot` lack dedicated Indian extension pages and rely on KVK referral.

---

## 10. Recommendations for Hackathon Demonstration

1. **Lead with Honest Framing:** Present LeafLens AI as a *preliminary screening and awareness tool*, highlighting the `98.40%` in-domain F1 (`0.9835` Macro F1) alongside the transparent `26.15%` PlantDoc domain-gap audit—judges reward scientific rigor over inflated field claims.
2. **Demo Quality Gatekeeper + Mismatch + Healthy Disclaimer:** Live-demo a sharp Tomato/Potato/Bell Pepper leaf (with 3-panel Grad-CAM), then show a blurry/dark rejection and a `crop_hint` mismatch warning.
3. **Keep `leaflens_model.pth` Frozen for Stability:** Do not retrain mid-event without a dedicated field-image dataset; focus pitch slides on the 5-state uncertainty architecture and ICAR/TNAU traceability.
