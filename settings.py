"""
Configuration for AI Accident Detection & Alert System.
"""

from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent.absolute()

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"
MODELS_DIR = PROJECT_ROOT / "models"
CONFIG_DIR = PROJECT_ROOT / "config"

# Create directories if they don't exist
for directory in [DATA_DIR, OUTPUT_DIR, MODELS_DIR, CONFIG_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
