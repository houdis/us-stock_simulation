import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Data directory
DATA_DIR = BASE_DIR / "data" / "sample"

# API Configuration
API_V1_PREFIX = "/api/v1"
PROJECT_NAME = "US Stock Backtesting System"
VERSION = "1.0.0"

# CORS
ALLOWED_ORIGINS = [
    "http://localhost:8000",
    "http://localhost:3000",
    "http://127.0.0.1:8000",
]

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
