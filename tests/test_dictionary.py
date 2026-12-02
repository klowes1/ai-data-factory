import json
from factory.catalog import load_catalog
from factory.config import DICTIONARY_PATH

def test_dictionary_matches_catalog():
    catalog = load_catalog()
    docs = json.loads(DICTIONARY_PATH.read_text())["tables"]
    for table, cols in catalog.items():
        assert set(cols) == set(docs[table]["columns"])

def test_no_todos_left():
    text = DICTIONARY_PATH.read_text()
    assert "TODO" not in text

ALLOWED_ROLES = {
    "dimension",
    "measure",
    "identifier",
    "date"
}

def test_roles_are_valid():
    docs = json.loads(DICTIONARY_PATH.read_text())["tables"]
    for table in docs.values():
        for name, col in table["columns"].items():
            assert col["role"] in ALLOWED_ROLES, f"{name}: {col['role']}"