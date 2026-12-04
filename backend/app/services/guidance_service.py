"""Agricultural guidance lookup service backed by verified static JSON."""

import json
from pathlib import Path
from typing import Any

from app.core.config import GUIDANCE_PATH, KVK_PORTAL_URL


class GuidanceService:
    """Loads and serves traceable crop/disease preventive guidance."""

    def __init__(self, guidance_path: Path = GUIDANCE_PATH) -> None:
        self.guidance_path = guidance_path
        self._data: dict[str, dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        with self.guidance_path.open("r", encoding="utf-8") as fh:
            self._data = json.load(fh)

    def get_guidance(self, class_name: str) -> dict[str, Any]:
        """Return guidance entry for a predicted class or a safe KVK fallback."""
        if class_name in self._data:
            return dict(self._data[class_name])

        crop = class_name.split("___")[0].replace("_", " ")
        return {
            "crop": crop,
            "condition_name": class_name,
            "condition_type": "disease",
            "is_healthy": False,
            "description": "No specific description found in local knowledge base.",
            "screening_disclaimer": "Preliminary AI screening prediction only, not a confirmed agricultural diagnosis.",
            "symptoms": ["No specific symptom description found in local knowledge base."],
            "preventive_measures": [
                "Consult your nearest Krishi Vigyan Kendra (KVK) for verified local advice."
            ],
            "source_title": "ICAR Krishi Vigyan Kendra (KVK) Portal",
            "source_institution": "ICAR KVK Portal",
            "source_url": KVK_PORTAL_URL,
            "applicability_note": "Fallback KVK referral.",
            "requires_kvk_referral": True,
        }
