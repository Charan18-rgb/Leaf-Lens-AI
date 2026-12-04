# LeafLens AI – Revision 3 Changelog

| # | Issue in Revision 2 | Correction in Revision 3 | Reason |
| :--- | :--- | :--- | :--- |
| 1 | 15-class image sum stated as `21,787` (~40.1%). | Corrected arithmetic to **`22,787` images** (~42.0% of 54,306). | Arithmetic error in sum of class counts. |
| 2 | PlantDoc GitHub (`2,598`, CC BY 4.0) and AgML mirror (`2,569`, CC BY-SA 4.0) were conflated. | Separated both variants; locked **Original PlantDoc GitHub** as primary evaluation source. | Variants have different counts, classes, and licences. |
| 3 | `Tomato leaf yellow virus` and generic `*_leaf` labels were marked usable. | Marked `Tomato leaf yellow virus`, `Tomato leaf`, `Potato leaf`, `Bell_pepper leaf`, and `Bell_pepper leaf spot` as **Uncertain / Excluded** from quantitative metrics. | Prevents fabricated overlap and unverified healthy-leaf assumptions. |
| 4 | Class imbalance (`152` vs `5,357`) lacked explicit limitation note. | Added explicit note that weighted loss/sampling do not create biological diversity. | Scientific honesty. |
| 5 | Optional green-pixel HSV heuristic was suggested for OOD. | Removed HSV leaf-detection claim; added optional **UI crop-selection step** and clearer OOD limits. | HSV green-pixel checks do not reliably identify leaves. |
| 6 | Disease-specific agricultural URLs were incomplete. | Mapped TNAU Agritech, ICAR-IIHR, ICAR-CPRI, and ICAR-NCIPM URLs; marked Spider Mites & Target Spot as KVK-referral. | Full traceability without invented dosages. |
| 7 | No-GPU + Path B risk was understated. | Explicitly noted that Path B (from scratch) on CPU within 24h carries high accuracy risk. | Realistic hardware planning. |
