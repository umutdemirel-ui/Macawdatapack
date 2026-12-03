#!/usr/bin/env python3
"""Structural validation for the generated Macaw's Unified packs."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DP = ROOT / "Macaws_Unified"
RP = ROOT / "Macaws_Unified_ResourcePack"

errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{path}: invalid JSON: {exc}")
        return None


# All JSON parses
for base in (DP, RP):
    for path in base.rglob("*.json"):
        load(path)

# pack.mcmeta format
for path, major, minor in (
    (DP / "pack.mcmeta", 121, 0),
    (RP / "pack.mcmeta", 97, 1),
):
    data = load(path)
    pack = data.get("pack", {}) if data else {}
    check(pack.get("min_format") == [major, minor], f"{path}: min_format must be [{major}, {minor}]")
    check(pack.get("max_format") == [major, minor], f"{path}: max_format must be [{major}, {minor}]")

# Model files / parents / textures
models_dir = RP / "assets" / "macaws_unified" / "models"
for path in models_dir.rglob("*.json"):
    data = load(path)
    if not data:
        continue
    parent = data.get("parent")
    if parent and parent.startswith("macaws_unified:"):
        rel = parent.split(":", 1)[1]
        check((models_dir / f"{rel}.json").exists(), f"{path}: missing parent {parent}")
    for key, value in (data.get("textures") or {}).items():
        if not isinstance(value, str) or value.startswith("#"):
            continue
        if value.startswith("macaws_unified:"):
            rel = value.split(":", 1)[1]
            check(
                (RP / "assets" / "macaws_unified" / "textures" / f"{rel}.png").exists(),
                f"{path}: missing texture {value}",
            )
        # Unnamespaced texture references resolve to the minecraft namespace.
        elif ":" not in value:
            pass

# Item model definitions
items_dir = RP / "assets" / "macaws_unified" / "items"
for path in items_dir.rglob("*.json"):
    data = load(path)
    if not data:
        continue
    model = data.get("model", {})
    check(model.get("type") == "minecraft:model", f"{path}: bad item model type")
    ref = model.get("model", "")
    if ref.startswith("macaws_unified:"):
        rel = ref.split(":", 1)[1]
        check((models_dir / f"{rel}.json").exists(), f"{path}: missing model {ref}")

# Registry consistency
registry_ids = set()
for family in ("paths", "trapdoors"):
    path = DP / "data" / "macaws_unified" / "function" / "registry" / f"{family}.mcfunction"
    check(path.exists(), f"missing registry {family}")
    if not path.exists():
        continue
    for line in path.read_text().splitlines():
        match = re.search(r"blocks\.([a-z0-9_]+) set value (\{.*\})", line)
        if not match:
            continue
        block_id, snbt = match.groups()
        registry_ids.add(block_id)
        check(f'"id":"{block_id}"' in snbt, f"{family}/{block_id}: id mismatch in registry")
        for item_model in re.findall(r'"minecraft:item_model":"([^"]+)"', snbt):
            check(item_model.startswith("macaws_unified:"), f"{family}/{block_id}: item_model not namespaced: {item_model}")
            check((items_dir / f"{item_model.split(':', 1)[1]}.json").exists(), f"{family}/{block_id}: missing item_model definition {item_model}")
        for next_key in re.findall(r'"next":"([^"]+)"', snbt):
            check(f'"{next_key}":' in snbt, f"{family}/{block_id}: next key {next_key} absent")
        for model in re.findall(r'"model":"macaws_unified:([^"]+)"', snbt):
            check((items_dir / f"{model}.json").exists(), f"{family}/{block_id}: missing item model {model}")
        # Placement and give functions must exist.
        check(
            (DP / "data" / "macaws_unified" / "function" / "blocks" / block_id / "place.mcfunction").exists(),
            f"{family}/{block_id}: missing place function",
        )
        check(
            (DP / "data" / "macaws_unified" / "function" / "give" / family / f"{block_id}.mcfunction").exists(),
            f"{family}/{block_id}: missing give function",
        )

# Generated state functions must only reference registered variant keys.
for family in ("paths", "trapdoors"):
    registry_file = DP / "data" / "macaws_unified" / "function" / "registry" / f"{family}.mcfunction"
    if not registry_file.exists():
        continue
    entries = {}
    for line in registry_file.read_text().splitlines():
        match = re.search(r"blocks\.([a-z0-9_]+) set value (\{.*\})", line)
        if match:
            entries[match.group(1)] = match.group(2)
    for block_id, snbt in entries.items():
        state_file = DP / "data" / "macaws_unified" / "function" / "blocks" / block_id / "state.mcfunction"
        if not state_file.exists():
            continue
        for line in state_file.read_text().splitlines():
            match = re.search(r'variant_key set value "([^"]+)"', line)
            if match:
                check(f'"{match.group(1)}":' in snbt, f"{state_file}: unknown variant {match.group(1)}")

# Function references
function_dirs = [DP / "data"]
function_files = {}
for base in function_dirs:
    for path in base.rglob("*.mcfunction"):
        rel = path.relative_to(base).with_suffix("")
        parts = rel.parts
        if len(parts) >= 3 and parts[1] == "function":
            function_files[f"{parts[0]}:{'/'.join(parts[2:])}"] = path
for name, path in function_files.items():
    for line in path.read_text().splitlines():
        for ref in re.findall(r"(?<!\S)\$?function\s+([a-z0-9_.-]+:[a-z0-9_/.-]+)", line):
            if ref.startswith("macaws_unified:") and not ref.endswith("/"):
                check(ref in function_files, f"{path}: calls missing function {ref}")
        if "$(id)" in line or "$(next" in line:
            pass  # macro body

# Advancements reward functions
for path in (DP / "data" / "macaws_unified" / "advancement").rglob("*.json"):
    data = load(path)
    if not data:
        continue
    func = data.get("rewards", {}).get("function")
    if func and func.startswith("macaws_unified:"):
        check(func in function_files, f"{path}: rewards missing function {func}")

# Recipes
recipe_dir = DP / "data" / "macaws_unified" / "recipe"
for path in recipe_dir.rglob("*.json"):
    data = load(path)
    if not data:
        continue
    result = data.get("result", {})
    rid = result.get("components", {}).get("minecraft:custom_data", {}).get("macaws_unified", {}).get("id")
    if rid:
        check(rid in registry_ids, f"{path}: unknown custom result {rid}")
    check(result.get("id", "").startswith("minecraft:"), f"{path}: bad result id")
    text = path.read_text()
    check("mcwpaths:" not in text and "mcwtrpdoors:" not in text, f"{path}: leftover mod namespace")

# Paintings
painting_dir = DP / "data" / "macaws_unified" / "painting_variant"
placeable = load(DP / "data" / "minecraft" / "tags" / "painting_variant" / "placeable.json") or {}
values = set(placeable.get("values", []))
for path in painting_dir.glob("*.json"):
    data = load(path)
    if not data:
        continue
    asset = data.get("asset_id", "")
    if asset.startswith("macaws_unified:"):
        rel = asset.split(":", 1)[1]
        check(
            (RP / "assets" / "macaws_unified" / "textures" / "painting" / f"{rel}.png").exists(),
            f"{path}: missing painting texture {asset}",
        )
    check(f"macaws_unified:{path.stem}" in values, f"{path}: missing from placeable tag")
    block_id = path.stem
    check(
        (RP / "assets" / "macaws_unified" / "textures" / "item" / "painting" / f"{block_id}.png").exists(),
        f"{path}: missing painting inventory icon",
    )
    item_def = RP / "assets" / "macaws_unified" / "items" / "painting" / f"{block_id}.json"
    check(item_def.exists(), f"{path}: missing painting item model definition")
    check(
        (RP / "assets" / "macaws_unified" / "models" / "item" / "painting" / f"{block_id}.json").exists(),
        f"{path}: missing painting item model",
    )
    give_function = DP / "data" / "macaws_unified" / "function" / "give" / "paintings" / f"{block_id}.mcfunction"
    check(give_function.exists(), f"{path}: missing give function")
    if give_function.exists():
        check(
            f'minecraft:item_model="macaws_unified:painting/{block_id}"' in give_function.read_text(),
            f"{give_function}: give function does not set the painting icon model",
        )
for value in values:
    if value.startswith("macaws_unified:"):
        check((painting_dir / f"{value.split(':')[1]}.json").exists(), f"placeable tag references missing {value}")

# No leftover mod namespaces in text assets
for base in (DP, RP):
    for path in base.rglob("*"):
        if path.suffix not in (".json", ".mcfunction", ".mcmeta"):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        check("mcwpaths:" not in text and "mcwtrpdoors:" not in text and "mcwpaintings:" not in text,
              f"{path}: leftover mod namespace")

if errors:
    print(f"VALIDATION FAILED ({len(errors)} errors)")
    for error in errors[:100]:
        print("  " + error)
    sys.exit(1)
print(f"VALIDATION OK: {len(function_files)} functions, {len(registry_ids)} registered blocks, "
      f"{len(list(recipe_dir.rglob('*.json')))} recipes, {len(list(painting_dir.glob('*.json')))} paintings")