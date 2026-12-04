# LeafLens AI – Final Changelog (Rev 3 → Rev 4)

| # | Issue in Revision 3 | Correction in Revision 4 | Reason |
| :--- | :--- | :--- | :--- |
| 1 | PlantVillage `54,306` vs `54,305` (`43,596 + 10,709`) discrepancy unaddressed. | Documented exact Hugging Face split counts (`43,596 + 10,709 = 54,305`) and added H1 commit-SHA reproducibility step. | Resolves version discrepancy transparently. |
| 2 | PlantDoc `2,598` vs `2,578` discrepancy unaddressed. | Documented README vs. folder-audit discrepancy and designated PlantDoc as exploratory field evaluation. | Prevents overstating cross-domain claims. |
| 3 | Agricultural guidance table lacked healthy classes and JSON schema. | Added all 15 categories (including Healthy), exact publication titles/URLs, and proposed `icar_guidance.json` schema. | Complete traceability. |
| 4 | Reduced-scope contingency lacked specific retained classes. | Defined objective H3 decision tree and 6-class reduced-scope contingency (Tomato/Potato Blights + Healthy). | Actionable fallback without arbitrary class removal. |
| 5 | Backend/Frontend directory trees and JSON response examples were abbreviated. | Added full proposed directory trees and request/response JSON examples for `/api/health` and `/api/analyze`. | Ready for parallel H3 development. |
