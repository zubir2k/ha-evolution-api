"""Fork-specific validation tests for metadata and translations."""
from __future__ import annotations

import json
from pathlib import Path

COMPONENT_DIR = Path(__file__).resolve().parent.parent / "custom_components" / "evolution_api"


def _collect_keys(obj: dict, prefix: str = "") -> set[str]:
    """Recursively collect all nested dictionary keys."""
    keys: set[str] = set()
    for key, value in obj.items():
        full_key = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            keys.update(_collect_keys(value, full_key))
        else:
            keys.add(full_key)
    return keys


def test_manifest_hassfest_key_order() -> None:
    """Ensure manifest.json follows strict Hassfest key ordering."""
    manifest = json.loads((COMPONENT_DIR / "manifest.json").read_text(encoding="utf-8"))
    keys = list(manifest.keys())
    assert keys[0] == "domain"
    assert keys[1] == "name"
    assert keys[2:] == sorted(keys[2:])
    assert manifest["domain"] == "evolution_api"
    assert manifest["version"] == "1.3.1"


def test_hacs_json_zip_release() -> None:
    """Ensure hacs.json configures zip_release matching release.yml."""
    hacs = json.loads((COMPONENT_DIR.parent.parent / "hacs.json").read_text(encoding="utf-8"))
    assert hacs["zip_release"] is True
    assert hacs["filename"] == "evolution_api.zip"
    assert hacs["homeassistant"] == "2025.3.0"


def test_translation_key_parity() -> None:
    """Ensure strings.json, en.json, and ms.json have identical keys."""
    strings = json.loads((COMPONENT_DIR / "strings.json").read_text(encoding="utf-8"))
    en = json.loads((COMPONENT_DIR / "translations" / "en.json").read_text(encoding="utf-8"))
    ms = json.loads((COMPONENT_DIR / "translations" / "ms.json").read_text(encoding="utf-8"))

    assert _collect_keys(strings) == _collect_keys(en)
    assert _collect_keys(en) == _collect_keys(ms)
    assert "{docs_url}" in ms["config"]["step"]["user"]["description"]
    assert "{example_url}" in ms["config"]["step"]["user"]["data_description"]["server_url"]
