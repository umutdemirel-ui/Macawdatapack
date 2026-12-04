#!/usr/bin/env python3
"""Macaw's Unified build script.

Generates the datapack and resource pack from the official Macaw's mod sources.
Only MIT-licensed sources are used for assets (Paths and Pavings, Trapdoors,
Paintings). All generated models/recipes/functions are rebuilt for the target
Minecraft version declared in version.json.

Usage:
    python3 tools/build.py

Environment:
    MACAW_SOURCES       directory containing the cloned source repositories
                        (default: /home/user/macaw_sources)
    MACAW_VANILLA       1.21.11 vanilla assets/minecraft directory
    MACAW_VANILLA_DATA  1.21.11 vanilla data/minecraft directory (used for
                        the replaceable block tag)
"""
from __future__ import annotations

import binascii
import json
import math
import os
import re
import shutil
import struct
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(os.environ.get("MACAW_SOURCES", "/home/user/macaw_sources"))
DP = ROOT / "Macaws_Unified"
RP = ROOT / "Macaws_Unified_ResourcePack"
VANILLA = Path(
    os.environ.get(
        "MACAW_VANILLA",
        SRC / "mc-assets" / "minecraft-assets-1.21.11" / "assets" / "minecraft",
    )
)
VANILLA_DATA = Path(
    os.environ.get(
        "MACAW_VANILLA_DATA",
        SRC / "mc-assets" / "minecraft-data-1.21.11" / "data" / "minecraft",
    )
)

PATHS = SRC / "Paths-Pavings" / "forge" / "src" / "main" / "resources"
TRAPDOORS = SRC / "Trapdoors" / "1.20.2" / "src" / "main" / "resources"
PAINTINGS = SRC / "Paintings" / "1.19.3" / "resources"

VERSION = json.loads((ROOT / "version.json").read_text())


class F(float):
    """Marker for SNBT float values."""


def snbt(value):
    if isinstance(value, bool):
        return "1b" if value else "0b"
    if isinstance(value, F):
        text = f"{float(value):.6f}".rstrip("0").rstrip(".")
        if text in ("", "-"):
            text = "0"
        return text + "f"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return snbt(F(value))
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(snbt(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(snbt(str(k)) + ":" + snbt(v) for k, v in value.items()) + "}"
    if value is None:
        return '""'
    raise TypeError(type(value))


def write_json(path: Path, data, indent=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=indent, ensure_ascii=False) + "\n", encoding="utf-8")


def write_text(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def title_case(name: str) -> str:
    return " ".join(part.capitalize() for part in name.replace("-", "_").split("_"))


def safe_id(name: str) -> str:
    return re.sub(r"[^a-z0-9_.-]+", "_", name.lower())


# ---------------------------------------------------------------------------
# Asset copying
# ---------------------------------------------------------------------------
def copy_assets(src: Path, dst: Path, namespace: str):
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(src)
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".json":
            text = path.read_text(encoding="utf-8")
            text = text.replace(f"{namespace}:", "macaws_unified:")
            # Normalize render_type to the namespaced form used by modern versions.
            text = re.sub(
                r'("render_type"\s*:\s*")([a-z_]+)(")',
                lambda m: m.group(1) + ("minecraft:" + m.group(2) if ":" not in m.group(2) else m.group(2)) + m.group(3),
                text,
            )
            target.write_text(text, encoding="utf-8")
        else:
            shutil.copy2(path, target)


# ---------------------------------------------------------------------------
# Model resolution (used to classify thin paths vs full paving blocks)
# ---------------------------------------------------------------------------
_model_cache = {}


def model_file(namespace: str, path: str) -> Path | None:
    if namespace == "mcwpaths":
        return PATHS / "assets" / "mcwpaths" / "models" / f"{path}.json"
    if namespace == "mcwtrpdoors":
        return TRAPDOORS / "assets" / "mcwtrpdoors" / "models" / f"{path}.json"
    if namespace == "minecraft":
        candidate = VANILLA / "models" / f"{path}.json"
        return candidate if candidate.exists() else None
    return None


def resolve_elements(namespace: str, path: str, seen=None):
    key = (namespace, path)
    if key in _model_cache:
        return _model_cache[key]
    seen = seen or set()
    if key in seen:
        return []
    seen.add(key)
    file = model_file(namespace, path)
    if not file or not file.exists():
        _model_cache[key] = []
        return []
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except Exception:
        _model_cache[key] = []
        return []
    if data.get("elements"):
        result = data["elements"]
    elif data.get("parent"):
        parent = data["parent"]
        if ":" in parent:
            pns, ppath = parent.split(":", 1)
        else:
            pns, ppath = "minecraft", parent
        result = resolve_elements(pns, ppath, seen)
    else:
        result = []
    _model_cache[key] = result
    return result


def model_height(namespace: str, path: str) -> float:
    elements = resolve_elements(namespace, path)
    if not elements:
        return 16.0  # cube_all and friends
    return max(float(e["to"][1]) for e in elements)


def is_thin_model(namespace: str, path: str) -> bool:
    return model_height(namespace, path) <= 1.0


# ---------------------------------------------------------------------------
# Quaternion helpers (blockstate x then y rotations, right-handed)
# ---------------------------------------------------------------------------
def quat_axis(axis: str, degrees: float):
    half = math.radians(degrees) / 2
    v = [0.0, 0.0, 0.0]
    v["xyz".index(axis)] = math.sin(half)
    return (v[0], v[1], v[2], math.cos(half))


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    )


def blockstate_quat(x: int, y: int):
    # Blockstate rotations are clockwise when viewed from the positive axis.
    return quat_mul(quat_axis("y", -y), quat_axis("x", -x))


def quat_nbt(q):
    return [F(round(v, 6)) for v in q]


# ---------------------------------------------------------------------------
# Item / component helpers
# ---------------------------------------------------------------------------
def item_components(block_id: str, kind: str, item_model: str):
    return {
        "minecraft:item_model": item_model if ":" in item_model else f"macaws_unified:{item_model}",
        "minecraft:custom_data": {"macaws_unified": {"id": block_id, "kind": kind}},
        "minecraft:item_name": {"translate": f"item.macaws_unified.{block_id}"},
        "minecraft:lore": [
            {"text": "Macaw's Unified", "color": "gray", "italic": False},
            {"text": title_case(kind), "color": "dark_gray", "italic": False},
        ],
    }


def item_stack(block_id: str, kind: str, base_item: str, item_model: str, count: int = 1):
    return {
        "id": base_item,
        "count": count,
        "components": item_components(block_id, kind, item_model),
    }


def result_stack(block_id: str, kind: str, base_item: str, item_model: str, count: int):
    return {
        "id": base_item,
        "count": count,
        "components": item_components(block_id, kind, item_model),
    }


def write_item_model(item_model_id: str, model_path: str):
    write_json(
        RP / "assets" / "macaws_unified" / "items" / f"{item_model_id}.json",
        {"model": {"type": "minecraft:model", "model": f"macaws_unified:{model_path}"}},
    )


# ---------------------------------------------------------------------------
# Blockstate parsing
# ---------------------------------------------------------------------------
def parse_blockstate(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    variants = {}
    if "variants" in data:
        for key, value in data["variants"].items():
            if isinstance(value, list):
                value = value[0]
            model = value["model"]
            ns, model_path = model.split(":", 1) if ":" in model else ("minecraft", model)
            variants[key] = {
                "model_ns": ns,
                "model_path": model_path,
                "x": int(value.get("x", 0)),
                "y": int(value.get("y", 0)),
            }
    return variants


def variant_model_name(variant):
    return f"{variant['model_ns']}:{variant['model_path']}"


# ---------------------------------------------------------------------------
# Registry generation
# ---------------------------------------------------------------------------
class Pack:
    def __init__(self):
        self.entries = {}
        self.registry_lines = {"paths": [], "trapdoors": [], "doors": [], "fences": [], "walls": [], "bridges": [], "roofs": []}
        self.lang = {}
        self.give_ids = {"paths": [], "trapdoors": [], "paintings": [], "doors": [], "fences": [], "walls": [], "bridges": [], "roofs": []}
        self.recipes = 0
        self.advancements = 0

    def add_entry(self, family: str, block_id: str, entry: dict):
        if block_id in self.entries:
            raise SystemExit(f"Duplicate block id: {block_id}")
        self.entries[block_id] = entry
        self.registry_lines[family].append(
            f"data modify storage macaws_unified:registry blocks.{block_id} set value {snbt(entry)}"
        )
        self.give_ids[family].append(block_id)

    def write_registry(self):
        for family, lines in self.registry_lines.items():
            write_text(
                DP / "data" / "macaws_unified" / "function" / "registry" / f"{family}.mcfunction",
                "# Generated by tools/build.py - do not edit\n" + "\n".join(lines) + "\n",
            )

    def write_place_files(self, family: str, block_id: str, base_item: str):
        advancement = {
            "criteria": {
                "requirement": {
                    "trigger": "minecraft:placed_block",
                    "conditions": {
                        "location": [
                            {
                                "condition": "minecraft:match_tool",
                                "predicate": {
                                    "items": base_item,
                                    "predicates": {
                                        "minecraft:custom_data": {
                                            "macaws_unified": {"id": block_id}
                                        }
                                    },
                                },
                            }
                        ]
                    },
                }
            },
            "rewards": {"function": f"macaws_unified:blocks/{block_id}/place"},
        }
        write_json(
            DP / "data" / "macaws_unified" / "advancement" / "blocks" / block_id / "place.json",
            advancement,
        )
        write_text(
            DP / "data" / "macaws_unified" / "function" / "blocks" / block_id / "place.mcfunction",
            f"advancement revoke @s only macaws_unified:blocks/{block_id}/place\n"
            f'data modify storage macaws_unified:ctx place set value {{id:"{block_id}"}}\n'
            "function macaws_unified:engine/place/start\n",
        )
        self.advancements += 1

    def write_give_function(self, family: str, block_id: str, base_item: str, item_model: str):
        components = item_components(block_id, self.entries[block_id]["kind"], item_model)
        give = f"give @s {base_item}[{','.join(f'{k}={snbt(v)}' for k, v in components.items())}]"
        write_text(
            DP / "data" / "macaws_unified" / "function" / "give" / family / f"{block_id}.mcfunction",
            give + "\n",
        )

    def write_state_function(self, block_id: str, lines: list[str]):
        write_text(
            DP / "data" / "macaws_unified" / "function" / "blocks" / block_id / "state.mcfunction",
            "# Generated by tools/build.py - do not edit\n" + "\n".join(lines) + "\n",
        )

    def write_pages(self, family: str, title: str, per_page: int = 10):
        ids = sorted(self.give_ids[family])
        pages = [ids[i : i + per_page] for i in range(0, len(ids), per_page)] or [[]]
        base = DP / "data" / "macaws_unified" / "function" / "give" / family
        for index, page in enumerate(pages, 1):
            lines = [
                f'tellraw @s [{{"text":"=== {title} ({index}/{len(pages)}) ===","color":"gold","bold":true}}]'
            ]
            for block_id in page:
                name = self.lang.get(f"item.macaws_unified.{block_id}", title_case(block_id))
                text = {
                    "text": name,
                    "color": "yellow",
                    "click_event": {
                        "action": "run_command",
                        "command": f"/function macaws_unified:give/{family}/{block_id}",
                    },
                    "hover_event": {"action": "show_text", "value": "Click to give"},
                }
                lines.append(f"tellraw @s {json.dumps(text, ensure_ascii=False)}")
            nav = []
            if index > 1:
                nav.append(
                    {
                        "text": "[Prev]",
                        "color": "aqua",
                        "click_event": {
                            "action": "run_command",
                            "command": f"/function macaws_unified:give/{family}/page{index - 1}",
                        },
                    }
                )
            if index < len(pages):
                nav.append(
                    {
                        "text": " [Next]",
                        "color": "aqua",
                        "click_event": {
                            "action": "run_command",
                            "command": f"/function macaws_unified:give/{family}/page{index + 1}",
                        },
                    }
                )
            if nav:
                lines.append(f"tellraw @s {json.dumps(nav, ensure_ascii=False)}")
            write_text(base / f"page{index}.mcfunction", "\n".join(lines) + "\n")
        write_text(base / "all.mcfunction", f"function macaws_unified:give/{family}/page1\n")
        if family == "doors":
            write_text(base / "give_set.mcfunction",
                       "# Direct access without chat-menu links; needs 14 free slots.\n" +
                       "\n".join(f"function macaws_unified:give/doors/{block_id}" for block_id in ids) + "\n")


def base_variant(model, x, y, base, scale=1.0, translation=(0, 0, 0), hy=0.0, hh=1.0, extra="view_range:1f", next_key=None):
    # ItemDisplayRenderer always applies an implicit 180-degree Y rotation
    # (Axis.YP.rotation(pi) in submitInner). Right-multiply our desired
    # blockstate rotation by the same 180 degrees so the final orientation
    # matches the blockstate model.
    rotation = quat_mul(blockstate_quat(x, y), quat_axis("y", 180))
    variant = {
        "model": model,
        "q": quat_nbt(rotation),
        "base": base,
        "base_id": base.split("[", 1)[0],
        "scale": F(scale),
        "tx": F(translation[0]),
        "ty": F(translation[1]),
        "tz": F(translation[2]),
        "hy": F(hy),
        "hh": F(hh),
        "hpy": F(hy - 0.5),
        "extra": extra,
    }
    if next_key:
        variant["next"] = next_key
    return variant


FULLBRIGHT = "view_range:1f,brightness:{sky:15,block:15}"


# ---------------------------------------------------------------------------
# Paths and Pavings
# ---------------------------------------------------------------------------
def build_paths(pack: Pack):
    assets = PATHS / "assets" / "mcwpaths"
    copy_assets(assets / "models", RP / "assets" / "macaws_unified" / "models", "mcwpaths")
    copy_assets(assets / "textures", RP / "assets" / "macaws_unified" / "textures", "mcwpaths")

    # Upstream model references a texture that is not shipped. Use vanilla snow.
    snow_model = RP / "assets" / "macaws_unified" / "models" / "block" / "snow_path.json"
    if snow_model.exists():
        snow_model.write_text(
            snow_model.read_text(encoding="utf-8").replace(
                "macaws_unified:block/snow_path", "minecraft:block/snow"
            ),
            encoding="utf-8",
        )

    lang_file = assets / "lang" / "en_us.json"
    mod_lang = json.loads(lang_file.read_text(encoding="utf-8")) if lang_file.exists() else {}

    blockstates = assets / "blockstates"
    for file in sorted(blockstates.glob("*.json")):
        block_id = file.stem
        variants_raw = parse_blockstate(file)
        if not variants_raw:
            continue
        keys = set(variants_raw)
        first = next(iter(variants_raw.values()))
        thin = is_thin_model(first["model_ns"], first["model_path"])

        if all(k.startswith("type=") for k in keys):
            kind = "slab"
        elif any("shape=" in k for k in keys):
            kind = "stairs"
        elif all(k.startswith("engraved=") for k in keys):
            kind = "engraved"
        elif all(k.startswith("flattened=") for k in keys):
            kind = "flattened"
        elif all(k.startswith("facing=") for k in keys):
            kind = "path" if thin else "paving"
        else:
            kind = "path" if thin else "paving"

        base_item = "minecraft:mushroom_stem"
        if kind == "slab":
            base_item = "minecraft:petrified_oak_slab"
        elif kind == "stairs":
            base_item = "minecraft:oak_stairs"

        variants = {}
        model_ids = {}
        state_lines = []
        for key, raw in variants_raw.items():
            model_path = raw["model_path"]
            x, y = raw["x"], raw["y"]
            if kind == "slab":
                slab_type = key.split("=")[1]
                model_id = block_id if slab_type == "bottom" else f"{block_id}_{slab_type}"
                base = f"minecraft:petrified_oak_slab[type={slab_type}]"
                hy = 0.0 if slab_type in ("bottom", "double") else 0.5
                hh = 1.0 if slab_type == "double" else 0.5
                extra = FULLBRIGHT if slab_type == "double" else "view_range:1f"
                anchor = {"bottom": (0, -0.25, 0), "top": (0, 0.25, 0), "double": (0, 0, 0)}[slab_type]
                scale = 1.01 if slab_type != "double" else 1.001
                trans = tuple((1 - scale) * c for c in anchor)
                variants[key] = base_variant(
                    f"macaws_unified:{model_id}", x, y, base, scale, trans, hy, hh, extra
                )
            elif kind == "stairs":
                shape = re.search(r"shape=([a-z_]+)", key).group(1)
                family = "straight" if shape == "straight" else ("inner" if shape.startswith("inner") else "outer")
                model_id = block_id if family == "straight" else f"{block_id}_{family}"
                state = key
                base = f"minecraft:oak_stairs[{state},waterlogged=false]"
                facing = re.search(r"facing=([a-z]+)", key).group(1)
                half = re.search(r"half=([a-z]+)", key).group(1)
                # The placed vanilla stair may be waterlogged or have a
                # different shape after a neighbour update. Match only the
                # properties that select the visual variant.
                state_predicate = f"minecraft:oak_stairs[facing={facing},half={half},shape={shape}]"
                state_lines.append(
                    f'execute if block ~ ~-0.5 ~ {state_predicate} run data modify storage macaws_unified:ctx variant_key set value "{key}"'
                )
                anchor = {"straight": (0.25, -0.25, 0), "inner": (0.25, -0.25, 0.25), "outer": (0.25, -0.25, 0.25)}[family]
                scale = 1.01
                trans = tuple((1 - scale) * c for c in anchor)
                variants[key] = base_variant(
                    f"macaws_unified:{model_id}", x, y, base, scale, trans, 0.0, 1.0, "view_range:1f"
                )
            elif kind == "engraved":
                value = key.split("=")[1]
                model_id = block_id if value == "false" else f"{block_id}_engraved"
                next_key = "engraved=true" if value == "false" else "engraved=false"
                variants[key] = base_variant(
                    f"macaws_unified:{model_id}", x, y, "minecraft:mushroom_stem", 1.001, (0, 0, 0), 0.0, 1.0, FULLBRIGHT, next_key
                )
            elif kind == "flattened":
                value = key.split("=")[1]
                model_id = block_id if value == "false" else f"{block_id}_flattened"
                next_key = "flattened=true" if value == "false" else "flattened=false"
                variants[key] = base_variant(
                    f"macaws_unified:{model_id}", x, y, "minecraft:mushroom_stem", 1.001, (0, 0, 0), 0.0, 1.0, FULLBRIGHT, next_key
                )
            else:
                model_id = block_id
                base = "minecraft:structure_void" if kind == "path" else "minecraft:mushroom_stem"
                scale = 1.0 if kind == "path" else 1.001
                extra = "view_range:1f" if kind == "path" else FULLBRIGHT
                variants[key or "default"] = base_variant(
                    f"macaws_unified:{model_id}", x, y, base, scale, (0, 0, 0), 0.0, 0.1 if kind == "path" else 1.0, extra
                )
            model_ids[model_id] = model_path

        # Create item model definitions (one per distinct model id).
        for model_id, model_path in model_ids.items():
            write_item_model(model_id, model_path)

        if state_lines:
            pack.write_state_function(block_id, state_lines)
        entry = {
            "id": block_id,
            "kind": kind,
            "placed_block": base_item,
            "item": item_stack(block_id, kind, base_item, block_id, 1),
            "variants": variants,
        }
        pack.add_entry("paths", block_id, entry)
        pack.write_place_files("paths", block_id, base_item)
        pack.write_give_function("paths", block_id, base_item, block_id)

        name = mod_lang.get(f"item.mcwpaths.{block_id}") or mod_lang.get(f"block.mcwpaths.{block_id}")
        pack.lang[f"item.macaws_unified.{block_id}"] = name or title_case(block_id)

    # Recipes
    recipe_dir = PATHS / "data" / "mcwpaths" / "recipe"
    for file in sorted(recipe_dir.glob("*.json")):
        data = json.loads(file.read_text(encoding="utf-8"))
        result = data.get("result", {})
        rid = (result.get("id") or result.get("item") or "").split(":")[-1]
        if rid not in pack.entries:
            print(f"  ! Paths recipe {file.name}: unknown result {rid}", file=sys.stderr)
            continue
        kind = pack.entries[rid]["kind"]
        base_item = pack.entries[rid]["placed_block"]
        out = {"type": data["type"]}
        if "group" in data:
            out["group"] = data["group"]
        if "category" in data:
            out["category"] = data["category"]
        if data["type"] == "minecraft:crafting_shapeless":
            out["ingredients"] = [normalize_ingredient(v) for v in data.get("ingredients", [])]
        elif data["type"] == "minecraft:stonecutting":
            out["ingredient"] = normalize_ingredient(data["ingredient"])
        else:
            print(f"  ! Paths recipe {file.name}: unsupported type {data['type']}", file=sys.stderr)
            continue
        out["result"] = result_stack(rid, kind, base_item, rid, int(result.get("count", 1)))
        write_json(DP / "data" / "macaws_unified" / "recipe" / "paths" / f"{file.stem}.json", out)
        pack.recipes += 1


def normalize_ingredient(value):
    if isinstance(value, str):
        return value if value.startswith("#") else value
    if isinstance(value, list):
        return [normalize_ingredient(v) for v in value]
    if isinstance(value, dict):
        if "item" in value:
            return value["item"]
        if "tag" in value:
            return "#" + value["tag"]
    raise ValueError(f"Unknown ingredient: {value}")


# ---------------------------------------------------------------------------
# Trapdoors
# ---------------------------------------------------------------------------
PRINT_BASE = {
    "print_bamboo": "minecraft:bamboo",
    "print_barred": "minecraft:crimson_trapdoor",
    "print_beach": "minecraft:jungle_trapdoor",
    "print_blossom": "minecraft:cherry_trapdoor",
    "print_classic": "minecraft:oak_trapdoor",
    "print_cottage": "minecraft:spruce_trapdoor",
    "print_four_panel": "minecraft:dark_oak_trapdoor",
    "print_mystic": "minecraft:warped_trapdoor",
    "print_paper": "minecraft:birch_trapdoor",
    "print_swamp": "minecraft:mangrove_trapdoor",
    "print_tropical": "minecraft:acacia_trapdoor",
}


def custom_trapdoor_ingredient(block_id: str):
    """Vanilla stand-in for a custom trapdoor used as a recipe ingredient.

    Minecraft 1.21.11 recipe ingredients do not accept item-stack predicates
    (the old ``{"items": ..., "predicates": {...}}`` form), so component-based
    custom items cannot be required by crafting recipes. Use the matching
    vanilla trapdoor instead of the custom glass/metal variants.
    """
    if block_id == "metal_trapdoor":
        return "minecraft:iron_trapdoor"
    if block_id.endswith("_glass_trapdoor"):
        wood = block_id[: -len("_glass_trapdoor")]
        return f"minecraft:{wood}_trapdoor"
    raise ValueError(f"No replacement for trapdoor ingredient {block_id}")


def trapdoor_ingredient(value):
    value = normalize_ingredient(value)
    if isinstance(value, list):
        return [trapdoor_ingredient(v) for v in value]
    if isinstance(value, dict):
        raise ValueError(f"Component ingredient is not supported by 1.21.11: {value}")
    if value.startswith("#"):
        return value
    if value.startswith("mcwtrpdoors:"):
        name = value.split(":", 1)[1]
        if name in PRINT_BASE:
            return PRINT_BASE[name]
        # Glass and metal trapdoors are custom items, but vanilla recipes
        # cannot match components; substitute their vanilla counterparts.
        if name == "metal_trapdoor" or name.endswith("_glass_trapdoor"):
            return custom_trapdoor_ingredient(name)
        raise ValueError(f"No replacement for trapdoor ingredient {value}")
    return value


def build_trapdoors(pack: Pack):
    assets = TRAPDOORS / "assets" / "mcwtrpdoors"
    copy_assets(assets / "models", RP / "assets" / "macaws_unified" / "models", "mcwtrpdoors")
    copy_assets(assets / "textures", RP / "assets" / "macaws_unified" / "textures", "mcwtrpdoors")

    # The upstream 1.20.2 archive omits two model sets even though it ships
    # their blockstates and textures. Rebuild those three model files from a
    # sibling style with the correct texture so the pack has no broken models.
    for broken, sibling, folder in (
        ("crimson_barred_trapdoor", "oak_barred_trapdoor", "barred"),
        ("warped_mystic_trapdoor", "crimson_mystic_trapdoor", "mystic"),
    ):
        for suffix in ("bottom", "open", "top"):
            target = RP / "assets" / "macaws_unified" / "models" / "block" / folder / f"{broken}_{suffix}.json"
            if target.exists():
                continue
            source = assets / "models" / "block" / folder / f"{sibling}_{suffix}.json"
            text = source.read_text(encoding="utf-8")
            text = text.replace("mcwtrpdoors:", "macaws_unified:")
            text = text.replace(f"macaws_unified:block/{folder}/{sibling}", f"macaws_unified:block/{folder}/{broken}")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")

    # Another upstream typo: the bamboo style points at a non-existent
    # "bamboo_bamboo_trapdoor" texture instead of the shipped bamboo one.
    for suffix in ("bottom", "open", "top"):
        model = RP / "assets" / "macaws_unified" / "models" / "block" / "bamboo" / f"bamboo_bamboo_trapdoor_{suffix}.json"
        if model.exists():
            model.write_text(
                model.read_text(encoding="utf-8").replace(
                    "macaws_unified:block/bamboo/bamboo_bamboo_trapdoor",
                    "macaws_unified:block/bamboo/bamboo_trapdoor",
                ),
                encoding="utf-8",
            )

    # Item models are generated from block models; upstream item/ folders
    # contain orphan references to models that do not exist.
    item_models = RP / "assets" / "macaws_unified" / "models" / "item"
    if item_models.exists():
        shutil.rmtree(item_models)

    lang_file = assets / "lang" / "en_us.json"
    mod_lang = json.loads(lang_file.read_text(encoding="utf-8")) if lang_file.exists() else {}

    for file in sorted((assets / "blockstates").glob("*.json")):
        block_id = file.stem
        variants_raw = parse_blockstate(file)
        if not variants_raw:
            continue
        variants = {}
        model_ids = {}
        state_lines = []
        for key, raw in variants_raw.items():
            model_path = raw["model_path"]
            x, y = raw["x"], raw["y"]
            half = re.search(r"half=([a-z]+)", key).group(1)
            opened = re.search(r"open=(true|false)", key).group(1) == "true"
            state_lines.append(
                f'execute if block ~ ~-0.5 ~ minecraft:oak_trapdoor[facing={re.search(r"facing=([a-z]+)", key).group(1)},half={half},open={str(opened).lower()}] run data modify storage macaws_unified:ctx variant_key set value "{key}"'
            )
            if opened:
                model_id = f"{block_id}_open"
                base = "minecraft:structure_void"
                hy, hh = 0.0, 1.0
                extra = FULLBRIGHT
            elif half == "top":
                model_id = f"{block_id}_top"
                base = "minecraft:petrified_oak_slab[type=top]"
                hy, hh = 0.5, 0.5
                extra = FULLBRIGHT
            else:
                model_id = block_id
                base = "minecraft:petrified_oak_slab[type=bottom]"
                hy, hh = 0.0, 0.5
                extra = FULLBRIGHT
            variants[key] = base_variant(
                f"macaws_unified:{model_id}", x, y, base, 1.001, (0, 0, 0), hy, hh, extra
            )
            variants[key]["open_state"] = opened
            variants[key]["runtime_version"] = 2
            model_ids[model_id] = model_path

        # Toggle targets: same facing/half, opposite open state.
        for key in list(variants):
            opened = re.search(r"open=(true|false)", key).group(1) == "true"
            next_key = key.replace(f"open={str(opened).lower()}", f"open={str(not opened).lower()}")
            variants[key]["next"] = next_key

        for model_id, model_path in model_ids.items():
            write_item_model(model_id, model_path)

        if state_lines:
            pack.write_state_function(block_id, state_lines)
        base_item = "minecraft:oak_trapdoor"
        entry = {
            "id": block_id,
            "kind": "trapdoor",
            "placed_block": base_item,
            "item": item_stack(block_id, "trapdoor", base_item, block_id, 1),
            "variants": variants,
        }
        pack.add_entry("trapdoors", block_id, entry)
        pack.write_place_files("trapdoors", block_id, base_item)
        pack.write_give_function("trapdoors", block_id, base_item, block_id)
        name = mod_lang.get(f"block.mcwtrpdoors.{block_id}") or mod_lang.get(f"item.mcwtrpdoors.{block_id}")
        pack.lang[f"item.macaws_unified.{block_id}"] = name or title_case(block_id)

    recipe_dir = TRAPDOORS / "data" / "mcwtrpdoors" / "recipes"
    for file in sorted(recipe_dir.glob("*.json")):
        data = json.loads(file.read_text(encoding="utf-8"))
        result = data.get("result", {})
        rid = (result.get("item") or result.get("id") or "").split(":")[-1]
        if rid.startswith("print_"):
            continue  # Print templates are replaced by their base materials.
        if rid not in pack.entries:
            print(f"  ! Trapdoor recipe {file.name}: unknown result {rid}", file=sys.stderr)
            continue
        if data["type"] != "minecraft:crafting_shaped":
            print(f"  ! Trapdoor recipe {file.name}: unsupported type {data['type']}", file=sys.stderr)
            continue
        out = {"type": "minecraft:crafting_shaped"}
        if "group" in data:
            out["group"] = data["group"]
        if "category" in data:
            out["category"] = data["category"]
        out["pattern"] = data["pattern"]
        out["key"] = {k: trapdoor_ingredient(v) for k, v in data.get("key", {}).items()}
        out["result"] = result_stack(rid, "trapdoor", "minecraft:oak_trapdoor", rid, int(result.get("count", 1)))
        write_json(DP / "data" / "macaws_unified" / "recipe" / "trapdoors" / f"{file.stem}.json", out)
        pack.recipes += 1


# ---------------------------------------------------------------------------
# Paintings
# ---------------------------------------------------------------------------
def png_size(path: Path):
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG: {path}")
    return struct.unpack(">II", header[16:24])


def png_chunks(data: bytes):
    pos = 8
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        yield data[pos + 4:pos + 8], data[pos + 8:pos + 8 + length]
        pos += length + 12


def decode_png(path: Path):
    """Small dependency-free PNG decoder for the 8-bit painting sources."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG: {path}")
    width = height = bit_depth = color_type = None
    palette = []
    alphas = []
    idat = []
    for kind, chunk in png_chunks(data):
        if kind == b"IHDR":
            width, height, bit_depth, color_type, _, _, interlace = struct.unpack(">IIBBBBB", chunk)
            if interlace:
                raise ValueError(f"Interlaced PNG is not supported: {path}")
        elif kind == b"PLTE":
            palette = [tuple(chunk[i:i + 3]) for i in range(0, len(chunk), 3)]
        elif kind == b"tRNS":
            alphas = list(chunk)
        elif kind == b"IDAT":
            idat.append(chunk)
    if color_type == 3:
        bpp = 1
        stride = (width * bit_depth + 7) // 8
    elif color_type == 2:
        bpp = 3
        stride = width * 3
    elif color_type == 6:
        bpp = 4
        stride = width * 4
    else:
        raise ValueError(f"Unsupported PNG color type {color_type}: {path}")
    raw = zlib.decompress(b"".join(idat))
    rows = []
    previous = [0] * stride
    pos = 0
    for _ in range(height):
        filter_type = raw[pos]
        pos += 1
        scan = list(raw[pos:pos + stride])
        pos += stride
        recon = [0] * stride
        for i, value in enumerate(scan):
            left = recon[i - bpp] if i >= bpp else 0
            above = previous[i]
            upper_left = previous[i - bpp] if i >= bpp else 0
            if filter_type == 0:
                predictor = 0
            elif filter_type == 1:
                predictor = left
            elif filter_type == 2:
                predictor = above
            elif filter_type == 3:
                predictor = (left + above) // 2
            elif filter_type == 4:
                p = left + above - upper_left
                pa, pb, pc = abs(p - left), abs(p - above), abs(p - upper_left)
                predictor = left if pa <= pb and pa <= pc else (above if pb <= pc else upper_left)
            else:
                raise ValueError(f"Unknown PNG filter {filter_type}: {path}")
            recon[i] = (value + predictor) & 0xFF
        rows.append(recon)
        previous = recon

    pixels = []
    for row in rows:
        if color_type == 3:
            if bit_depth == 8:
                indices = row
            else:
                indices = []
                mask = (1 << bit_depth) - 1
                for byte in row:
                    for shift in range(8 - bit_depth, -1, -bit_depth):
                        indices.append((byte >> shift) & mask)
                indices = indices[:width]
            pixels.append([
                (*palette[index], alphas[index] if index < len(alphas) else 255)
                for index in indices
            ])
        elif color_type == 2:
            pixels.append([(row[i], row[i + 1], row[i + 2], 255) for i in range(0, len(row), 3)])
        else:
            pixels.append([tuple(row[i:i + 4]) for i in range(0, len(row), 4)])
    return width, height, pixels


def write_icon_png(source: Path, target: Path, size: int = 16):
    """Render a painting into a square item icon, preserving aspect ratio."""
    width, height, pixels = decode_png(source)
    scale = min(size / width, size / height)
    icon_w = max(1, min(size, round(width * scale)))
    icon_h = max(1, min(size, round(height * scale)))
    offset_x = (size - icon_w) // 2
    offset_y = (size - icon_h) // 2
    canvas = [[(0, 0, 0, 0) for _ in range(size)] for _ in range(size)]
    for y in range(icon_h):
        source_y = min(height - 1, int(y * height / icon_h))
        for x in range(icon_w):
            source_x = min(width - 1, int(x * width / icon_w))
            canvas[offset_y + y][offset_x + x] = pixels[source_y][source_x]
    raw = b"".join(
        b"\x00" + bytes(channel for pixel in row for channel in pixel)
        for row in canvas
    )

    def chunk(kind, payload):
        return (
            struct.pack(">I", len(payload))
            + kind
            + payload
            + struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)
        )

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def build_paintings(pack: Pack):
    texture_dir = PAINTINGS / "assets" / "mcwpaintings" / "textures" / "painting"
    values = []
    for file in sorted(texture_dir.glob("*.png")):
        block_id = safe_id(file.stem)
        width_px, height_px = png_size(file)
        width = max(1, min(16, width_px // 16))
        height = max(1, min(16, height_px // 16))
        target = RP / "assets" / "macaws_unified" / "textures" / "painting" / f"{block_id}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, target)
        # The vanilla painting item uses one generic icon. Give every variant
        # its own item model so the browser/inventory shows the actual artwork.
        icon = RP / "assets" / "macaws_unified" / "textures" / "item" / "painting" / f"{block_id}.png"
        write_icon_png(file, icon)
        write_json(
            RP / "assets" / "macaws_unified" / "models" / "item" / "painting" / f"{block_id}.json",
            {
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"macaws_unified:item/painting/{block_id}"},
            },
        )
        write_item_model(f"painting/{block_id}", f"item/painting/{block_id}")
        title = title_case(block_id)
        write_json(
            DP / "data" / "macaws_unified" / "painting_variant" / f"{block_id}.json",
            {
                "asset_id": f"macaws_unified:{block_id}",
                "width": width,
                "height": height,
                "title": {"translate": f"painting.macaws_unified.{block_id}.title"},
                "author": {"text": "SketchMacaw"},
            },
        )
        pack.lang[f"painting.macaws_unified.{block_id}.title"] = title
        values.append(f"macaws_unified:{block_id}")
        pack.give_ids["paintings"].append(block_id)
        write_text(
            DP / "data" / "macaws_unified" / "function" / "give" / "paintings" / f"{block_id}.mcfunction",
            f'give @s minecraft:painting[minecraft:painting/variant="macaws_unified:{block_id}",'
            f'minecraft:item_model="macaws_unified:painting/{block_id}"]\n',
        )
    write_json(DP / "data" / "minecraft" / "tags" / "painting_variant" / "placeable.json", {"values": values})


# ---------------------------------------------------------------------------
# Static data: hub, tags, advancements
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Original vanilla-textured Doors, Fences and Walls
# ---------------------------------------------------------------------------
#
# These families are original implementations for the unified datapack.  They
# do not use the upstream Doors or Fences/Walls archives (which do not ship
# their assets).  Geometry, item models, recipes and placement data are built
# here from scratch and only vanilla Minecraft textures are referenced.
WOODS = [
    ("oak", "minecraft:oak_planks", "minecraft:oak_fence"),
    ("spruce", "minecraft:spruce_planks", "minecraft:spruce_fence"),
    ("birch", "minecraft:birch_planks", "minecraft:birch_fence"),
    ("jungle", "minecraft:jungle_planks", "minecraft:jungle_fence"),
    ("acacia", "minecraft:acacia_planks", "minecraft:acacia_fence"),
    ("dark_oak", "minecraft:dark_oak_planks", "minecraft:dark_oak_fence"),
    ("mangrove", "minecraft:mangrove_planks", "minecraft:mangrove_fence"),
    ("cherry", "minecraft:cherry_planks", "minecraft:cherry_fence"),
    ("bamboo", "minecraft:bamboo_planks", "minecraft:bamboo_fence"),
    ("crimson", "minecraft:crimson_planks", "minecraft:crimson_fence"),
    ("warped", "minecraft:warped_planks", "minecraft:warped_fence"),
    ("pale_oak", "minecraft:pale_oak_planks", "minecraft:pale_oak_fence"),
]

# material id, crafting ingredient, texture, matching vanilla wall carrier
WALL_MATERIALS = [
    ("cobblestone", "minecraft:cobblestone", "minecraft:block/cobblestone", "minecraft:cobblestone_wall"),
    ("mossy_cobblestone", "minecraft:mossy_cobblestone", "minecraft:block/mossy_cobblestone", "minecraft:mossy_cobblestone_wall"),
    ("stone_brick", "minecraft:stone_bricks", "minecraft:block/stone_bricks", "minecraft:stone_brick_wall"),
    ("mossy_stone_brick", "minecraft:mossy_stone_bricks", "minecraft:block/mossy_stone_bricks", "minecraft:mossy_stone_brick_wall"),
    ("brick", "minecraft:bricks", "minecraft:block/bricks", "minecraft:brick_wall"),
    ("mud_brick", "minecraft:mud_bricks", "minecraft:block/mud_bricks", "minecraft:mud_brick_wall"),
    ("sandstone", "minecraft:sandstone", "minecraft:block/sandstone_bottom", "minecraft:sandstone_wall"),
    ("red_sandstone", "minecraft:red_sandstone", "minecraft:block/red_sandstone_bottom", "minecraft:red_sandstone_wall"),
    ("granite", "minecraft:granite", "minecraft:block/granite", "minecraft:granite_wall"),
    ("diorite", "minecraft:diorite", "minecraft:block/diorite", "minecraft:diorite_wall"),
    ("andesite", "minecraft:andesite", "minecraft:block/andesite", "minecraft:andesite_wall"),
    ("prismarine", "minecraft:prismarine", "minecraft:block/prismarine", "minecraft:prismarine_wall"),
    ("blackstone", "minecraft:blackstone", "minecraft:block/blackstone", "minecraft:blackstone_wall"),
    ("end_stone_brick", "minecraft:end_stone_bricks", "minecraft:block/end_stone_bricks", "minecraft:end_stone_brick_wall"),
    # Vanilla has no purpur wall; a cobblestone wall is used as the visible
    # functional carrier and the custom model supplies the purpur appearance.
    ("purpur", "minecraft:purpur_block", "minecraft:block/purpur_block", "minecraft:cobblestone_wall"),
]

DOOR_FACINGS = {"north": 0, "east": 90, "south": 180, "west": 270}


def cuboid(x1, y1, z1, x2, y2, z2, texture="#all"):
    return {
        "from": [x1, y1, z1],
        "to": [x2, y2, z2],
        "faces": {
            face: {"texture": texture}
            for face in ("north", "east", "south", "west", "up", "down")
        },
    }


def write_element_model(path: Path, elements, textures, gui=False, door=False, render_type=None):
    data = {
        "parent": "minecraft:block/block",
        "textures": textures,
        "elements": elements,
    }
    if render_type:
        data["render_type"] = render_type
    if gui:
        scale = 0.40 if door else 0.62
        data["display"] = {
            "gui": {
                "rotation": [30, 225, 0],
                "translation": [0, -2 if door else 0, 0],
                "scale": [scale, scale, scale],
            },
            "fixed": {
                "rotation": [0, 180, 0],
                "scale": [0.5, 0.5, 0.5],
            },
            "ground": {
                "translation": [0, 3, 0],
                "scale": [0.25, 0.25, 0.25],
            },
        }
    write_json(path, data)


def raw_door_elements(open_state: bool, glass: bool):
    """Two-block-high original door model; north is the closed front."""
    if glass:
        if not open_state:
            return [
                cuboid(1, 1, 1, 15, 31, 2),
                cuboid(0, 0, 0, 16, 2, 3, "#frame"),
                cuboid(0, 30, 0, 16, 32, 3, "#frame"),
                cuboid(0, 2, 0, 2, 30, 3, "#frame"),
                cuboid(14, 2, 0, 16, 30, 3, "#frame"),
                cuboid(2, 15, 0, 14, 17, 3, "#frame"),
                cuboid(12, 14, 3, 14, 18, 4, "#handle"),
            ]
        return [
            cuboid(1, 1, 1, 2, 31, 15),
            cuboid(0, 0, 0, 3, 2, 16, "#frame"),
            cuboid(0, 30, 0, 3, 32, 16, "#frame"),
            cuboid(0, 2, 0, 3, 30, 2, "#frame"),
            cuboid(0, 2, 14, 3, 30, 16, "#frame"),
            cuboid(0, 15, 2, 3, 17, 14, "#frame"),
            cuboid(3, 14, 12, 4, 18, 14, "#handle"),
        ]
    if not open_state:
        return [
            cuboid(0, 0, 0, 16, 32, 3),
            cuboid(0, 0, 3, 16, 2, 4),
            cuboid(0, 30, 3, 16, 32, 4),
            cuboid(0, 2, 3, 2, 30, 4),
            cuboid(14, 2, 3, 16, 30, 4),
            cuboid(2, 15, 3, 14, 17, 4),
            cuboid(12, 14, 4, 14, 18, 5, "#handle"),
        ]
    return [
        cuboid(0, 0, 0, 3, 32, 16),
        cuboid(3, 0, 0, 4, 2, 16),
        cuboid(3, 30, 0, 4, 32, 16),
        cuboid(3, 2, 0, 4, 30, 2),
        cuboid(3, 2, 14, 4, 30, 16),
        cuboid(3, 15, 2, 4, 17, 14),
        cuboid(4, 14, 12, 5, 18, 14, "#handle"),
    ]


def door_elements(open_state: bool, glass: bool):
    """Tile two-block geometry without default UVs leaving the sprite bounds.

    Default model UV generation uses 16 - y; y=32 would yield -16. Split
    vertical elements at the block boundary and specify local per-face UVs.
    Geometry bounds and world scale stay unchanged.
    """
    result = []
    for element in raw_door_elements(open_state, glass):
        x1, y1, z1 = element["from"]
        x2, y2, z2 = element["to"]
        cuts = sorted({y1, y2} | ({16} if y1 < 16 < y2 else set()))
        for bottom, top in zip(cuts, cuts[1:]):
            texture = element["faces"]["north"]["texture"]
            part = cuboid(x1, bottom, z1, x2, top, z2, texture)
            offset = 16 if bottom >= 16 else 0
            local_bottom, local_top = bottom-offset, top-offset
            uvs = {
                "north": [16-x2, 16-local_top, 16-x1, 16-local_bottom],
                "south": [x1, 16-local_top, x2, 16-local_bottom],
                "west": [z1, 16-local_top, z2, 16-local_bottom],
                "east": [16-z2, 16-local_top, 16-z1, 16-local_bottom],
                "up": [x1, z1, x2, z2],
                "down": [x1, 16-z2, x2, 16-z1],
            }
            for face, uv in uvs.items():
                part["faces"][face]["uv"] = uv
            result.append(part)
    return result


def fence_elements(north: bool, south: bool, east: bool, west: bool):
    """Picket-fence silhouette.

    The lower structure matches the vanilla fence envelope so the functional
    vanilla fence carrier is fully hidden by the custom display model.
    """
    elements = [
        cuboid(6, 0, 6, 10, 16, 10),
        cuboid(5, 16, 5, 11, 17, 11),
    ]
    if north:
        elements += [
            cuboid(7, 6, 0, 9, 9, 6),
            cuboid(7, 12, 0, 9, 15, 6),
            cuboid(6, 9, 0, 10, 16, 2),
        ]
    if south:
        elements += [
            cuboid(7, 6, 10, 9, 9, 16),
            cuboid(7, 12, 10, 9, 15, 16),
            cuboid(6, 9, 14, 10, 16, 16),
        ]
    if east:
        elements += [
            cuboid(10, 6, 7, 16, 9, 9),
            cuboid(10, 12, 7, 16, 15, 9),
            cuboid(14, 9, 6, 16, 16, 10),
        ]
    if west:
        elements += [
            cuboid(0, 6, 7, 6, 9, 9),
            cuboid(0, 12, 7, 6, 15, 9),
            cuboid(0, 9, 6, 2, 16, 10),
        ]
    return elements


def wall_elements(north: bool, south: bool, east: bool, west: bool):
    """Garden-wall silhouette covering both low and tall vanilla wall states."""
    elements = [
        cuboid(4, 0, 4, 12, 16, 12),
        cuboid(3, 14, 3, 13, 17, 13),
    ]
    if north:
        elements.append(cuboid(4, 0, 0, 12, 16, 8))
    if south:
        elements.append(cuboid(4, 0, 8, 12, 16, 16))
    if east:
        elements.append(cuboid(8, 0, 4, 16, 16, 12))
    if west:
        elements.append(cuboid(0, 0, 4, 8, 16, 12))
    return elements


def connection_key(mask: int) -> str:
    return (
        f"north={'true' if mask & 1 else 'false'},"
        f"south={'true' if mask & 2 else 'false'},"
        f"east={'true' if mask & 4 else 'false'},"
        f"west={'true' if mask & 8 else 'false'}"
    )


def connection_suffix(mask: int) -> str:
    return f"n{int(bool(mask & 1))}s{int(bool(mask & 2))}e{int(bool(mask & 4))}w{int(bool(mask & 8))}"


def fence_base(base_item: str, mask: int) -> str:
    return (
        f"{base_item}[north={str(bool(mask & 1)).lower()},"
        f"south={str(bool(mask & 2)).lower()},"
        f"east={str(bool(mask & 4)).lower()},"
        f"west={str(bool(mask & 8)).lower()},waterlogged=false]"
    )


def wall_base(base_item: str, mask: int) -> str:
    return (
        f"{base_item}[north={'low' if mask & 1 else 'none'},"
        f"south={'low' if mask & 2 else 'none'},"
        f"east={'low' if mask & 4 else 'none'},"
        f"west={'low' if mask & 8 else 'none'},up=true,waterlogged=false]"
    )


def write_blockstate(block_id: str, variants: dict):
    write_json(
        RP / "assets" / "macaws_unified" / "blockstates" / f"{block_id}.json",
        {"variants": variants},
    )


def write_shaped_recipe(pack: Pack, family: str, block_id: str, pattern, key, count):
    entry = pack.entries[block_id]
    out = {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": pattern,
        "key": key,
        "result": result_stack(
            block_id, entry["kind"], entry["placed_block"], block_id, count
        ),
    }
    write_json(DP / "data" / "macaws_unified" / "recipe" / family / f"{block_id}.json", out)
    pack.recipes += 1


def build_doors(pack: Pack):
    materials = [
        (f"{wood}_panel_door", planks, "minecraft:block/" + wood + "_planks", False)
        for wood, planks, _ in WOODS
    ]
    materials += [
        ("iron_panel_door", "minecraft:iron_ingot", "minecraft:block/iron_block", False),
        ("glass_panel_door", "minecraft:glass", "minecraft:block/glass", True),
    ]
    for block_id, ingredient, texture, glass in materials:
        textures = {
            "particle": texture,
            "all": texture,
            "frame": "minecraft:block/iron_block",
            "handle": "minecraft:block/iron_block",
        }
        closed_path = f"block/{block_id}_closed"
        open_path = f"block/{block_id}_open"
        render_type = "minecraft:cutout" if glass else None
        write_element_model(
            RP / "assets" / "macaws_unified" / "models" / f"{closed_path}.json",
            door_elements(False, glass),
            textures,
            render_type=render_type,
        )
        write_element_model(
            RP / "assets" / "macaws_unified" / "models" / f"{open_path}.json",
            door_elements(True, glass),
            textures,
            render_type=render_type,
        )
        write_element_model(
            RP / "assets" / "macaws_unified" / "models" / "item" / f"{block_id}.json",
            door_elements(False, glass),
            textures,
            gui=True,
            door=True,
            render_type=render_type,
        )

        variants = {}
        blockstate_variants = {}
        for facing, rotation in DOOR_FACINGS.items():
            for opened in (False, True):
                key = f"facing={facing},open={str(opened).lower()}"
                model_path = open_path if opened else closed_path
                model_id = f"{block_id}_{'open' if opened else 'closed'}_{facing}"
                write_item_model(model_id, model_path)
                blockstate_variants[key] = {
                    "model": f"macaws_unified:{model_path}",
                    "y": rotation,
                }
                base = "minecraft:structure_void" if opened else "minecraft:barrier"
                variant = base_variant(
                    f"macaws_unified:{model_id}",
                    0,
                    rotation,
                    base,
                    1.0,
                    (0, 0, 0),
                    0.0,
                    2.0,
                    FULLBRIGHT,
                )
                variant["top_base"] = base
                variant["open_state"] = opened
                variant["runtime_version"] = 2
                variant["next"] = f"facing={facing},open={str(not opened).lower()}"
                variants[key] = variant
        # Resource aliases keep existing, not-yet-loaded world entities visible
        # until the ownership-preserving maintenance migration refreshes them.
        for facing in DOOR_FACINGS:
            if facing != "north":
                write_item_model(f"{block_id}_{facing}", closed_path)
        # The item uses a centred two-block-high render, not a state model.
        write_item_model(block_id, f"item/{block_id}")
        write_blockstate(block_id, blockstate_variants)

        entry = {
            "id": block_id,
            "kind": "door",
            "placed_block": "minecraft:mushroom_stem",
            "item": item_stack(block_id, "door", "minecraft:mushroom_stem", block_id, 1),
            "variants": variants,
        }
        pack.add_entry("doors", block_id, entry)
        pack.write_place_files("doors", block_id, "minecraft:mushroom_stem")
        pack.write_give_function("doors", block_id, "minecraft:mushroom_stem", block_id)
        pack.lang[f"item.macaws_unified.{block_id}"] = title_case(block_id)
        write_shaped_recipe(
            pack,
            "doors",
            block_id,
            ["PP", "PP", "PP"],
            {"P": ingredient},
            3,
        )


def build_fences(pack: Pack):
    for wood, planks, fence_item in WOODS:
        block_id = f"{wood}_picket_fence"
        texture = "minecraft:block/" + wood + "_planks"
        textures = {"particle": texture, "all": texture}
        variants = {}
        blockstate_variants = {}
        for mask in range(16):
            key = connection_key(mask)
            model_id = f"{block_id}_{connection_suffix(mask)}"
            model_path = f"block/{model_id}"
            elements = fence_elements(
                bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
            )
            write_element_model(
                RP / "assets" / "macaws_unified" / "models" / f"{model_path}.json",
                elements,
                textures,
            )
            write_item_model(model_id, model_path)
            blockstate_variants[key] = {"model": f"macaws_unified:{model_path}"}
            variants[key] = base_variant(
                f"macaws_unified:{model_id}",
                0,
                0,
                fence_base(fence_item, mask),
                1.001,
                (0, 0, 0),
                0.0,
                1.5,
                FULLBRIGHT,
            )
        write_element_model(
            RP / "assets" / "macaws_unified" / "models" / "item" / f"{block_id}.json",
            fence_elements(False, False, False, False),
            textures,
            gui=True,
        )
        write_item_model(block_id, f"item/{block_id}")
        write_blockstate(block_id, blockstate_variants)

        entry = {
            "id": block_id,
            "kind": "fence",
            "placed_block": fence_item,
            "item": item_stack(block_id, "fence", fence_item, block_id, 1),
            "variants": variants,
        }
        pack.add_entry("fences", block_id, entry)
        pack.write_place_files("fences", block_id, fence_item)
        pack.write_give_function("fences", block_id, fence_item, block_id)
        pack.lang[f"item.macaws_unified.{block_id}"] = title_case(block_id)
        write_shaped_recipe(
            pack,
            "fences",
            block_id,
            ["PSP", "PSP"],
            {"P": planks, "S": "minecraft:stick"},
            3,
        )


def build_walls(pack: Pack):
    for material, ingredient, texture, wall_item in WALL_MATERIALS:
        block_id = f"{material}_garden_wall"
        textures = {"particle": texture, "all": texture}
        variants = {}
        blockstate_variants = {}
        for mask in range(16):
            key = connection_key(mask)
            model_id = f"{block_id}_{connection_suffix(mask)}"
            model_path = f"block/{model_id}"
            elements = wall_elements(
                bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)
            )
            write_element_model(
                RP / "assets" / "macaws_unified" / "models" / f"{model_path}.json",
                elements,
                textures,
            )
            write_item_model(model_id, model_path)
            blockstate_variants[key] = {"model": f"macaws_unified:{model_path}"}
            variants[key] = base_variant(
                f"macaws_unified:{model_id}",
                0,
                0,
                wall_base(wall_item, mask),
                1.001,
                (0, 0, 0),
                0.0,
                1.5,
                FULLBRIGHT,
            )
        write_element_model(
            RP / "assets" / "macaws_unified" / "models" / "item" / f"{block_id}.json",
            wall_elements(False, False, False, False),
            textures,
            gui=True,
        )
        write_item_model(block_id, f"item/{block_id}")
        write_blockstate(block_id, blockstate_variants)

        entry = {
            "id": block_id,
            "kind": "wall",
            "placed_block": wall_item,
            "item": item_stack(block_id, "wall", wall_item, block_id, 1),
            "variants": variants,
        }
        pack.add_entry("walls", block_id, entry)
        pack.write_place_files("walls", block_id, wall_item)
        pack.write_give_function("walls", block_id, wall_item, block_id)
        pack.lang[f"item.macaws_unified.{block_id}"] = title_case(block_id)
        write_shaped_recipe(
            pack,
            "walls",
            block_id,
            ["PPP", "PPP"],
            {"P": ingredient},
            6,
        )



def register_building_piece(pack, family, block_id, kind, carrier, variants, states, pattern, ingredients, count):
    entry = {"id": block_id, "kind": kind, "placed_block": carrier,
             "item": item_stack(block_id, kind, carrier, block_id, 1), "variants": variants}
    pack.add_entry(family, block_id, entry)
    pack.write_place_files(family, block_id, carrier)
    pack.write_give_function(family, block_id, carrier, block_id)
    pack.lang[f"item.macaws_unified.{block_id}"] = title_case(block_id)
    write_blockstate(block_id, states)
    write_shaped_recipe(pack, family, block_id, pattern, ingredients, count)


def build_deck_or_eave(pack, family, block_id, texture, ingredient, bridge=False):
    variants, states = {}, {}
    for slab_type in ("bottom", "top", "double"):
        model_id = block_id if slab_type == "bottom" else f"{block_id}_{slab_type}"
        lo, hi = {"bottom": (0, 8), "top": (8, 16), "double": (0, 16)}[slab_type]
        if bridge:
            # Full walking surface above longitudinal support beams. All
            # geometry stays inside the one-cell slab collision envelope.
            elements = [cuboid(0, hi-3, 0, 16, hi, 16),
                        cuboid(1, lo, 0, 4, hi-3, 16),
                        cuboid(12, lo, 0, 15, hi-3, 16)]
        else:
            elements = [cuboid(0, lo, 0, 16, hi, 16)]
        model_path = f"block/{model_id}"
        write_element_model(RP / "assets/macaws_unified/models" / f"{model_path}.json",
                            elements, {"all": texture, "particle": texture})
        write_item_model(model_id, model_path)
        key = f"type={slab_type}"
        variants[key] = base_variant(f"macaws_unified:{model_id}", 0, 0,
            f"minecraft:petrified_oak_slab[type={slab_type}]", 1.001,
            (0, 0, 0), 0.5 if slab_type == "top" else 0,
            1 if slab_type == "double" else 0.5)
        states[key] = {"model": f"macaws_unified:{model_path}"}
    pattern = ["PSP"] if bridge else ["PPP"]
    ingredients = {"P": ingredient, "S": "minecraft:stick"} if bridge else {"P": ingredient}
    register_building_piece(pack, family, block_id, "slab", "minecraft:petrified_oak_slab",
                            variants, states, pattern, ingredients, 6)


def build_bridges_and_roofs(pack):
    for wood, planks, _ in WOODS:
        build_deck_or_eave(pack, "bridges", f"{wood}_bridge_deck",
                           f"minecraft:block/{wood}_planks", planks, bridge=True)
    materials = [(wood, planks, f"minecraft:block/{wood}_planks") for wood, planks, _ in WOODS]
    materials += [("brick", "minecraft:bricks", "minecraft:block/bricks"),
                  ("deepslate_tile", "minecraft:deepslate_tiles", "minecraft:block/deepslate_tiles"),
                  ("prismarine", "minecraft:prismarine", "minecraft:block/prismarine")]
    vanilla_states = json.loads((VANILLA / "blockstates/oak_stairs.json").read_text())["variants"]
    for material, ingredient, texture in materials:
        build_deck_or_eave(pack, "roofs", f"{material}_roof_eave", texture, ingredient)
        block_id = f"{material}_roof_stairs"
        variants, states, state_lines = {}, {}, []
        for shape, parent in (("straight", "stairs"), ("inner", "inner_stairs"), ("outer", "outer_stairs")):
            model_id = block_id if shape == "straight" else f"{block_id}_{shape}"
            write_json(RP / "assets/macaws_unified/models/block" / f"{model_id}.json",
                       {"parent": f"minecraft:block/{parent}",
                        "textures": {"bottom": texture, "top": texture, "side": texture}})
            write_item_model(model_id, f"block/{model_id}")
        for key, raw in vanilla_states.items():
            shape = re.search(r"shape=([a-z_]+)", key).group(1)
            model_family = "straight" if shape == "straight" else shape.split("_")[0]
            model_id = block_id if model_family == "straight" else f"{block_id}_{model_family}"
            x, y = raw.get("x", 0), raw.get("y", 0)
            variants[key] = base_variant(f"macaws_unified:{model_id}", x, y,
                f"minecraft:oak_stairs[{key},waterlogged=false]", 1.001)
            states[key] = {"model": f"macaws_unified:block/{model_id}", "x": x, "y": y}
            state_lines.append(f'execute if block ~ ~-0.5 ~ minecraft:oak_stairs[{key}] run data modify storage macaws_unified:ctx variant_key set value "{key}"')
        register_building_piece(pack, "roofs", block_id, "stairs", "minecraft:oak_stairs",
                                variants, states, ["P  ", "PP ", "PPP"], {"P": ingredient}, 4)
        write_text(DP / "data/macaws_unified/function/blocks" / block_id / "state.mcfunction",
                   "# Generated roof stair state detection\n" + "\n".join(state_lines) + "\n")


def build_original_families(pack: Pack):
    build_doors(pack)
    build_fences(pack)
    build_walls(pack)
    build_bridges_and_roofs(pack)


def format_pair(value) -> list[int]:
    """Turn a version.json pack format such as 94.1 into [94, 1]."""
    major_text, _, minor_text = f"{value:.1f}".partition(".")
    return [int(major_text), int(minor_text)]


def write_pack_metadata():
    data_format = format_pair(VERSION["data_pack_format"])
    resource_format = format_pair(VERSION["resource_pack_format"])
    write_json(
        DP / "pack.mcmeta",
        {
            "pack": {
                "description": f"Macaw's Unified - Building blocks datapack for Minecraft Java {VERSION['minecraft']}",
                "pack_format": data_format[0],
                "min_format": data_format,
                "max_format": data_format,
            }
        },
    )
    write_json(
        RP / "pack.mcmeta",
        {
            "pack": {
                "description": f"Macaw's Unified - Resource pack for Minecraft Java {VERSION['minecraft']}",
                "pack_format": resource_format[0],
                "min_format": resource_format,
                "max_format": resource_format,
            }
        },
    )


def write_static(pack: Pack):
    write_pack_metadata()

    # Function tags
    write_json(DP / "data" / "minecraft" / "tags" / "function" / "load.json", {"values": ["macaws_unified:load"]})

    # Raycast pass-through tag
    write_json(
        DP / "data" / "macaws_unified" / "tags" / "block" / "ray_pass.json",
        {
            "values": [
                "#minecraft:replaceable",
                "minecraft:air",
                "minecraft:cave_air",
                "minecraft:void_air",
                "minecraft:water",
                "minecraft:lava",
                "minecraft:bubble_column",
                "minecraft:kelp",
                "minecraft:kelp_plant",
                "minecraft:seagrass",
                "minecraft:tall_seagrass",
            ]
        },
    )

    # Structure-void bases must not be replaceable. The vanilla
    # `minecraft:replaceable` tag contains structure_void, which would let
    # players overwrite a custom block's base and would make our ray pass
    # through existing paths/open trapdoors. Reproduce the target version's
    # vanilla list without structure_void. Structure void is a technical block
    # that is not obtainable in survival, so this has no normal-gameplay side
    # effect beyond making our invisible bases stable.
    replaceable_file = VANILLA_DATA / "tags" / "block" / "replaceable.json"
    if not replaceable_file.exists():
        raise SystemExit(
            f"Missing vanilla tag data: {replaceable_file}. "
            "Set MACAW_VANILLA_DATA to the 1.21.11 data/minecraft directory."
        )
    vanilla_replaceable = json.loads(replaceable_file.read_text(encoding="utf-8"))["values"]
    replaceable = [value for value in vanilla_replaceable if value != "minecraft:structure_void"]
    write_json(
        DP / "data" / "minecraft" / "tags" / "block" / "replaceable.json",
        {"replace": True, "values": replaceable},
    )

    # Entity interaction advancements
    for name, trigger, function in (
        ("left_click", "minecraft:player_hurt_entity", "macaws_unified:engine/break/start"),
        ("right_click", "minecraft:player_interacted_with_entity", "macaws_unified:engine/interact/start"),
    ):
        write_json(
            DP / "data" / "macaws_unified" / "advancement" / "engine" / f"{name}.json",
            {
                "criteria": {
                    "requirement": {
                        "trigger": trigger,
                        "conditions": {
                            "entity": [
                                {
                                    "condition": "minecraft:entity_properties",
                                    "entity": "this",
                                    "predicate": {
                                        "type": "minecraft:interaction",
                                        "entity_tags": {
                                            "all_of": ["macaws_unified.hitbox"]
                                        },
                                    },
                                }
                            ]
                        },
                    }
                },
                "rewards": {"function": function},
            },
        )

    # Fence/wall connection scan tags. Custom carriers are vanilla fences and
    # walls, so these also connect to the equivalent vanilla blocks. Fences
    # and walls intentionally use separate tags, matching vanilla connection
    # rules instead of joining every fence to every wall.
    write_json(
        DP / "data" / "macaws_unified" / "tags" / "block" / "connectable.json",
        {"values": ["#minecraft:fences", "#minecraft:walls"]},
    )
    write_json(
        DP / "data" / "macaws_unified" / "tags" / "block" / "fence_connectable.json",
        {"values": ["#minecraft:fences", "#minecraft:fence_gates"]},
    )
    write_json(
        DP / "data" / "macaws_unified" / "tags" / "block" / "wall_connectable.json",
        {"values": ["#minecraft:walls"]},
    )

    # Give hub
    def browser_line(entries):
        components = []
        for label, family, count, noun in entries:
            components.append(
                json.dumps(
                    {
                        "text": label,
                        "color": "yellow",
                        "click_event": {
                            "action": "run_command",
                            "command": f"/function macaws_unified:give/{family}/all",
                        },
                        "hover_event": {
                            "action": "show_text",
                            "value": f"{count} {noun}",
                        },
                    },
                    ensure_ascii=False,
                )
            )
        return "tellraw @s [" + ",".join(components) + "]"

    hub = [
        'tellraw @s [{"text":"\\n=== Macaw\'s Unified - Item Browser ===","color":"gold","bold":true}]',
        browser_line(
            [
                ("[Paths & Pavings]", "paths", len(pack.give_ids["paths"]), "blocks"),
                ("  [Trapdoors]", "trapdoors", len(pack.give_ids["trapdoors"]), "blocks"),
                ("  [Paintings]", "paintings", len(pack.give_ids["paintings"]), "paintings"),
            ]
        ),
        browser_line(
            [
                ("[Doors]", "doors", len(pack.give_ids["doors"]), "blocks"),
                ("  [Fences]", "fences", len(pack.give_ids["fences"]), "blocks"),
                ("  [Walls]", "walls", len(pack.give_ids["walls"]), "blocks"),
                ("  [Bridges]", "bridges", len(pack.give_ids["bridges"]), "blocks"),
                ("  [Roofs]", "roofs", len(pack.give_ids["roofs"]), "blocks"),
            ]
        ),
        'tellraw @s [{"text":"Other families (requires mod or not included): Stairs/Balconies, Windows, Furniture, Lights.","color":"gray"}]',
        'tellraw @s [{"text":"=================================","color":"gold"}]',
    ]
    write_text(DP / "data" / "macaws_unified" / "function" / "give" / "all.mcfunction", "\n".join(hub) + "\n")

    # Lang file
    write_json(RP / "assets" / "macaws_unified" / "lang" / "en_us.json", pack.lang)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate(pack: Pack):
    errors = []
    # Every item model referenced by item_model must exist.
    for block_id, entry in pack.entries.items():
        for variant in entry["variants"].values():
            model_id = variant["model"].split(":", 1)[1]
            item_file = RP / "assets" / "macaws_unified" / "items" / f"{model_id}.json"
            if not item_file.exists():
                errors.append(f"{block_id}: missing item model definition {model_id}")
                continue
            data = json.loads(item_file.read_text())
            model_path = data["model"]["model"].split(":", 1)[1]
            if not (RP / "assets" / "macaws_unified" / "models" / f"{model_path}.json").exists():
                errors.append(f"{block_id}: missing model {model_path}")
    # Every painting variant needs an inventory icon and item model.
    for painting in (DP / "data" / "macaws_unified" / "painting_variant").glob("*.json"):
        block_id = painting.stem
        icon = RP / "assets" / "macaws_unified" / "textures" / "item" / "painting" / f"{block_id}.png"
        item_def = RP / "assets" / "macaws_unified" / "items" / "painting" / f"{block_id}.json"
        model = RP / "assets" / "macaws_unified" / "models" / "item" / "painting" / f"{block_id}.json"
        if not icon.exists():
            errors.append(f"{painting}: missing inventory icon {icon.name}")
        if not item_def.exists():
            errors.append(f"{painting}: missing item model definition painting/{block_id}")
        if not model.exists():
            errors.append(f"{painting}: missing item model painting/{block_id}")
    # Every recipe result must have a registry entry.
    for recipe in (DP / "data" / "macaws_unified" / "recipe").rglob("*.json"):
        data = json.loads(recipe.read_text())
        result = data["result"]
        rid = (
            result.get("components", {})
            .get("minecraft:custom_data", {})
            .get("macaws_unified", {})
            .get("id")
        ) or result["id"].split(":")[-1]
        if rid not in pack.entries:
            errors.append(f"{recipe}: unknown result {rid}")
    if errors:
        print("VALIDATION ERRORS:", file=sys.stderr)
        for error in errors[:50]:
            print("  " + error, file=sys.stderr)
        raise SystemExit(1)
    print(f"Validation OK: {len(pack.entries)} blocks, {pack.recipes} recipes, {pack.advancements} advancements")


def package():
    """Create the distributable datapack and resource-pack archives."""
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    for folder in (DP, RP):
        archive = dist / f"{folder.name}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(folder.rglob("*")):
                if path.is_file():
                    bundle.write(path, path.relative_to(folder).as_posix())
        print(f"Packaged {archive.relative_to(ROOT)}")


def main():
    # Clean generated directories but keep static engine files.
    for path in [
        DP / "data" / "macaws_unified" / "advancement" / "blocks",
        DP / "data" / "macaws_unified" / "function" / "blocks",
        DP / "data" / "macaws_unified" / "function" / "give",
        DP / "data" / "macaws_unified" / "function" / "debug",
        DP / "data" / "macaws_unified" / "function" / "registry",
        DP / "data" / "macaws_unified" / "recipe",
        DP / "data" / "macaws_unified" / "painting_variant",
        RP / "assets" / "macaws_unified" / "items",
        RP / "assets" / "macaws_unified" / "models",
        RP / "assets" / "macaws_unified" / "blockstates",
        RP / "assets" / "macaws_unified" / "textures",
        RP / "assets" / "macaws_unified" / "lang",
        DP / "data" / "minecraft" / "tags" / "painting_variant",
    ]:
        if path.exists():
            shutil.rmtree(path)

    pack = Pack()
    build_paths(pack)
    build_trapdoors(pack)
    build_paintings(pack)
    build_original_families(pack)
    pack.write_registry()
    pack.write_pages("paths", "Paths & Pavings")
    pack.write_pages("trapdoors", "Trapdoors")
    pack.write_pages("paintings", "Paintings")
    pack.write_pages("doors", "Doors")
    pack.write_pages("fences", "Fences")
    pack.write_pages("walls", "Walls")
    pack.write_pages("bridges", "Bridges")
    pack.write_pages("roofs", "Roofs")
    write_static(pack)
    validate(pack)
    package()
    print("Build complete.")


if __name__ == "__main__":
    main()
