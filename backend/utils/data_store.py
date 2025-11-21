"""Simple JSON data store for StudyBuddy backend."""
from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_FILE = DATA_DIR / "packages.json"

_lock = Lock()


def _ensure_storage() -> None:
    if not DATA_DIR.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text(json.dumps({"packages": []}, indent=2))


def _read() -> Dict[str, Any]:
    _ensure_storage()
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write(data: Dict[str, Any]) -> None:
    _ensure_storage()
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def list_packages() -> List[Dict[str, Any]]:
    with _lock:
        data = _read()
        return data.get("packages", [])


def save_package(package: Dict[str, Any]) -> None:
    with _lock:
        data = _read()
        packages = data.get("packages", [])
        packages.append(package)
        data["packages"] = packages
        _write(data)


def get_package(package_id: str) -> Optional[Dict[str, Any]]:
    with _lock:
        data = _read()
        for pkg in data.get("packages", []):
            if pkg["id"] == package_id:
                return pkg
    return None


def update_package(package_id: str, updated_package: Dict[str, Any]) -> None:
    with _lock:
        data = _read()
        packages = data.get("packages", [])
        for idx, pkg in enumerate(packages):
            if pkg["id"] == package_id:
                packages[idx] = updated_package
                break
        data["packages"] = packages
        _write(data)

