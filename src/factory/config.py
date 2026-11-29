from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "liquor.duckdb"
DICTIONARY_PATH = ROOT / "config" / "dictionary.json"
LOG_DIR = ROOT / "logs"