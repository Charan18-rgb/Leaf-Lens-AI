# LeafLens AI – Revision 5 Changelog (Final Documentation Freeze)

| # | Issue in Revision 4 | Correction in Revision 5 | Reason |
| :--- | :--- | :--- | :--- |
| 1 | Mermaid diagram needed verification of all 11 components + separate optional branches. | Completed and verified valid Mermaid flowchart covering all mandatory steps and dotted optional branches for Grad-CAM and SQLite. | Complete architectural traceability. |
| 2 | Guidance table grouped Tomato diseases and didn't strictly separate Bell Pepper vs. Chilli. | Replaced with a **disease-wise reference table** using exact TNAU Agritech page titles/URLs; marked Tomato Leaf Mold, Tomato Target Spot, and Bell Pepper Bacterial Spot as lacking verified Indian disease-specific pages and routed to KVK. | Prevents substituting chilli advisories for Bell Pepper or inventing missing pages. |
| 3 | PlantDoc folder counts (`2,342` train + `236` test = `2,578`) and discrepancy rules needed precision. | Explicitly documented `2,598` (paper) vs `2,578` (`2,342 + 236` repo folders) without inventing causes, and added duplicate-hash/contamination exclusion rules. | Accurate dataset documentation. |
| 4 | Healthy prediction & Spider Mites wording needed refinement. | Added exact healthy message (*"No supported disease pattern detected..."*), classified Spider Mites as a **pest-related condition**, and updated title/scope to *Plant Disease and Pest-Related Condition Screening*. | Prevents overclaiming disease-free status or misclassifying pests. |
| 5 | `crop_hint` behaviour was underspecified. | Defined strict rule: `crop_hint` never overrides model evidence; triggers `crop_mismatch_warning` on conflict. | Prevents falsified predictions. |
| 6 | API lacked separate error/status specs and dynamic `/api/health`. | Added distinct responses & HTTP codes (`200`, `400`, `413`, `503`, `500`) and dynamic `model_loaded` reporting on `/api/health`. | Complete backend contract. |
| 7 | Feasibility section needed explicit Outcome A / B / C tiers. | Added Outcome A (15-class), Outcome B (6-class), and Outcome C (last-resort baseline) with explicit H18 hardware/data conditions. | Realistic 24-hour risk management. |
