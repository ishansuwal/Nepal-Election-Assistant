
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from src.ingestion.pipeline import run_ingestion


if __name__ == "__main__":
    run_ingestion()
