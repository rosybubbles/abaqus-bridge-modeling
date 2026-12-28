"""Minimal, tolerant Abaqus keyword/data parser for static validation."""
from __future__ import annotations

import re
from pathlib import Path


def parse_params(line: str) -> tuple[str, dict[str, str]]:
    parts = [p.strip() for p in line.split(",")]
    keyword = parts[0].upper().strip()
    params: dict[str, str] = {}
    for p in parts[1:]:
        if not p:
            continue
        if "=" in p:
            k, v = p.split("=", 1)
            params[k.strip().upper()] = v.strip()
        else:
            params[p.strip().upper()] = "TRUE"
    return keyword, params


def parse_inp(path: str | Path) -> dict:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    comments = [ln.strip() for ln in lines if ln.strip().startswith("**")]
    blocks = []
    current = None
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        if s.startswith("**"):
            continue
        if s.startswith("*"):
            keyword, params = parse_params(s)
            current = {"keyword": keyword, "params": params, "data": [], "line": 0}
            blocks.append(current)
        else:
            if current is not None:
                current["data"].append(s)
    return {"path": str(path), "comments": comments, "blocks": blocks}


def nums(line: str) -> list[float]:
    out = []
    for tok in re.split(r"[,\s]+", line.strip()):
        if not tok:
            continue
        try:
            out.append(float(tok))
        except ValueError:
            raise ValueError(f"Expected numeric token, got {tok!r} in {line!r}")
    return out


def ints(line: str) -> list[int]:
    out = []
    for tok in re.split(r"[,\s]+", line.strip()):
        if not tok:
            continue
        try:
            out.append(int(float(tok)))
        except ValueError:
            raise ValueError(f"Expected integer token, got {tok!r} in {line!r}")
    return out


def is_number(tok: str) -> bool:
    try:
        float(tok)
        return True
    except ValueError:
        return False
