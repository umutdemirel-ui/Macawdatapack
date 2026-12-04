#!/usr/bin/env python3
"""Generate docs/inventory.json and docs/inventory.md from the built packs."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DP = ROOT / "Macaws_Unified"


def read_registry(family):
    rows = []
    path = DP / "data" / "macaws_unified" / "function" / "registry" / f"{family}.mcfunction"
    for line in path.read_text().splitlines():
        match = re.search(r"blocks\.([a-z0-9_]+) set value (\{.*\})", line)
        if not match:
            continue
        block_id, snbt = match.groups()
        kind = re.search(r'"kind":"([^"]+)"', snbt).group(1)
        base = re.search(r'"placed_block":"([^"]+)"', snbt).group(1)
        variants = len(re.findall(r'"model":"macaws_unified:', snbt))
        rows.append({"id": block_id, "kind": kind, "placed_block": base, "variants": variants})
    return rows


def main():
    paths = read_registry("paths")
    trapdoors = read_registry("trapdoors")
    doors = read_registry("doors")
    fences = read_registry("fences")
    walls = read_registry("walls")
    bridges = read_registry("bridges")
    roofs = read_registry("roofs")
    paintings = []
    for path in sorted((DP / "data" / "macaws_unified" / "painting_variant").glob("*.json")):
        data = json.loads(path.read_text())
        paintings.append(
            {
                "id": path.stem,
                "asset_id": data["asset_id"],
                "width": data["width"],
                "height": data["height"],
            }
        )
    inventory = {
        "paths": paths,
        "trapdoors": trapdoors,
        "doors": doors,
        "fences": fences,
        "walls": walls,
        "bridges": bridges,
        "roofs": roofs,
        "paintings": paintings,
    }
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "inventory.json").write_text(
        json.dumps(inventory, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    lines = [
        "# Envanter",
        "",
        "Bu dosya `tools/make_inventory.py` ile üretilmiştir.",
        "",
        f"- Paths & Pavings: **{len(paths)}** blok",
        f"- Trapdoors: **{len(trapdoors)}** blok",
        f"- Doors: **{len(doors)}** blok (özgün, vanilla dokulu)",
        f"- Fences: **{len(fences)}** blok (özgün, vanilla dokulu)",
        f"- Walls: **{len(walls)}** blok (özgün, vanilla dokulu)",
        f"- Bridges: **{len(bridges)}** blok",
        f"- Roofs: **{len(roofs)}** blok",
        f"- Paintings: **{len(paintings)}** tablo",
        "",
        "## Paths & Pavings türleri",
        "",
    ]
    counts = {}
    for row in paths:
        counts[row["kind"]] = counts.get(row["kind"], 0) + 1
    for kind in sorted(counts):
        lines.append(f"- `{kind}`: {counts[kind]}")
    lines += ["", "## Blok listesi", "", "| ID | Tür | Varyant | Taşıyıcı |", "|---|---|---|"]
    for row in paths + trapdoors + doors + fences + walls + bridges + roofs:
        lines.append(
            f"| `{row['id']}` | {row['kind']} | {row['variants']} | `{row['placed_block']}` |"
        )
    lines += ["", "## Tablolar", "", "| ID | Varlık | Boyut (blok) |", "|---|---|---|"]
    for row in paintings:
        lines.append(f"| `{row['id']}` | `{row['asset_id']}` | {row['width']}×{row['height']} |")
    lines.append("")
    (ROOT / "docs" / "inventory.md").write_text("\n".join(lines), encoding="utf-8")
    print(
        f"Inventory: {len(paths)} paths, {len(trapdoors)} trapdoors, "
        f"{len(doors)} doors, {len(fences)} fences, {len(walls)} walls, "
        f"{len(bridges)} bridges, {len(roofs)} roofs, "
        f"{len(paintings)} paintings"
    )


if __name__ == "__main__":
    main()