import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "models"
ENHANCED_DIR = BASE_DIR / "enhanced_files"
BACKUP_DIR = BASE_DIR / "backups"

# Model configuration
MODEL_CONFIG = {
    "mistral": {
        "path": MODELS_DIR / "Mistral-7B-Instruct.gguf",
        "n_ctx": 4096,
        "temperature": 0.2
    },
    "phi2": {
        "path": MODELS_DIR / "phi-2.Q4_0.gguf",
        "n_ctx": 2048,
        "temperature": 0.2
    }
}

# Default model to use
DEFAULT_MODEL = "mistral"

# Ensure directories exist
for directory in [ENHANCED_DIR, BACKUP_DIR]:
    directory.mkdir(exist_ok=True)