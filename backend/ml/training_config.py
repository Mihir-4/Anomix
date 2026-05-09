from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
DEFAULT_DATASET_PATH = DATA_DIR / "synthetic_transactions.csv"
