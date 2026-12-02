import json

from factory.catalog import load_catalog
from factory.config import DICTIONARY_PATH

catalog = load_catalog()
existing = {}
if DICTIONARY_PATH.exists():
    existing = json.loads(DICTIONARY_PATH.read_text())

doc = {"tables": {}}
for table, cols in catalog.items():
    old = existing.get("tables", {}).get(table, {})
    old_cols = old.get("columns", {})
    doc["tables"][table] = {
        "description": old.get("description", "TODO"),
        "grain": old.get("grain", "TODO"),
        "notes": old.get("notes", []),
        "columns": {
            col: old_cols.get(
                col, {"description": "TODO", "role": "TODO", "sensitive": False}
            )
            for col in cols
        },
    }

DICTIONARY_PATH.parent.mkdir(exist_ok=True)
DICTIONARY_PATH.write_text(json.dumps(doc, indent=2) + "\n")
print(f"Wrote {DICTIONARY_PATH}")