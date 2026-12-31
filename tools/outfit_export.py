"""Export grouped outfit checklists as formula-safe CSV or deterministic JSON."""
from __future__ import annotations

import csv
import io
import json

from tools.outfits import Outfit, group_by_occasion


def csv_cell(value: object) -> str:
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text


def export_outfits_csv(outfits: list[Outfit]) -> str:
    grouped = group_by_occasion(outfits)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["occasion", "name", "pieces"])
    for occasion, items in grouped.items():
        for outfit in items:
            if outfit.pieces < 1:
                raise ValueError(f"outfit '{outfit.name}' must have at least 1 piece")
            writer.writerow([csv_cell(occasion), csv_cell(outfit.name), outfit.pieces])
    return buf.getvalue()


def export_outfits_json(outfits: list[Outfit]) -> str:
    grouped = group_by_occasion(outfits)
    payload = {
        occasion: [{"name": o.name, "pieces": o.pieces} for o in items]
        for occasion, items in grouped.items()
    }
    return json.dumps(payload, indent=2, sort_keys=True)
