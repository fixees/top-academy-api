"""Ensure SDK string paths cover journal SPA inventory."""

from __future__ import annotations

import re
from pathlib import Path

SDK_ROOT = Path(__file__).resolve().parents[2] / "src"
SPA_LIST = Path(__file__).resolve().parents[1] / "fixtures" / "spa_endpoints_found.txt"


def _sdk_paths() -> set[str]:
    known: set[str] = set()
    for p in SDK_ROOT.rglob("*.py"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.findall(r"""["'](/[a-zA-Z0-9_./-]{3,120})["']""", text):
            known.add(m.split("?")[0].rstrip("/"))
    return known


def test_spa_endpoints_are_in_sdk() -> None:
    if not SPA_LIST.is_file():
        # Allow running SDK tests without sibling bot checkout.
        return
    spa = {
        ln.strip().rstrip("/")
        for ln in SPA_LIST.read_text(encoding="utf-8").splitlines()
        if ln.strip().startswith("/")
    }
    known = _sdk_paths()
    missing = sorted(spa - known)
    assert not missing, "SPA endpoints missing in SDK:\n" + "\n".join(missing)
