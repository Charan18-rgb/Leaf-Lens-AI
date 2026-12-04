"""Application configuration and constants for LeafLens AI."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
MODELS_DIR = BASE_DIR / "models"
DB_PATH = BASE_DIR / "leaflens_history.db"
GUIDANCE_PATH = DATA_DIR / "icar_guidance.json"
DEFAULT_MODEL_PATH = MODELS_DIR / "leaflens_model.pth"

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
MIN_IMAGE_DIM = 128

# Provisional quality thresholds (calibrated against validation & blurry/dark test images)
MIN_LAPLACIAN_BLUR_VAR = 35.0
MIN_BRIGHTNESS = 25.0
MAX_BRIGHTNESS = 240.0
MIN_CONTRAST_STD = 12.0

# Provisional softmax confidence threshold (calibrated on validation split)
CONFIDENCE_THRESHOLD = 0.65

SUPPORTED_CROPS = ("Tomato", "Potato", "Bell Pepper")

# Alphabetical order matching torchvision.datasets.ImageFolder class_to_idx
CLASS_NAMES = [
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

KVK_PORTAL_URL = "https://kvk.icar.gov.in/"
