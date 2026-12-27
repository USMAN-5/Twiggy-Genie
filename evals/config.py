import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = ROOT_DIR / "data" / "intents.json"

OUTPUT_DIR = ROOT_DIR / "evals"

BASE_URL = os.getenv(
    "EVAL_BASE_URL",
    "http://127.0.0.1:8000"
)

REQUEST_TIMEOUT = 180.0

MINIMUM_TEST_CASES = 25

DEFAULT_BUDGET = 1000

REQUEST_DELAY = 30