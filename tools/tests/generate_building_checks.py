#!/usr/bin/env python3
"""Generate destructive, isolated-server bridge/roof state checks.

Usage: python3 tools/tests/generate_building_checks.py /path/to/test/data/test/function
The output uses the test namespace and overwrites 100,0,100. Disposable worlds only.
"""
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
checks = []
for family in ('bridges', 'roofs'):
    for line in (root / f'Macaws_Unified/data/macaws_unified/function/registry/{family}.mcfunction').read_text().splitlines():
        if ' set value ' not in line:
            continue
        raw = line.split(' set value ', 1)[1]
        # Strip SNBT numeric type suffixes, never quoted string contents.
        raw = re.sub(r'"(?:\\.|[^"\\])*"|(-?\d+(?:\.\d+)?)[fb](?=[,}\]])',
                     lambda m: m[1] if m[1] is not None else m[0], raw)
        entry = json.loads(raw)
        for key, variant in entry['variants'].items():
            checks.append([
                'kill @e[type=minecraft:item_display,tag=macaws_unified.block]',
                'kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]',
                'setblock 100 0 100 air',
                f'data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.{entry["id"]}',
                f'data modify storage macaws_unified:ctx variant_key set value "{key}"',
                'execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx',
                f'execute unless block 100 0 100 {variant["base"]} run say FAIL_BUILDING_BASE {entry["id"]} {key}',
                f'execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{{model:"{variant["model"]}"}} run say FAIL_BUILDING_MODEL {entry["id"]} {key}',
                f'execute unless entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_BUILDING_HITBOX {entry["id"]} {key}',
            ])
chunks = [checks[i:i+40] for i in range(0, len(checks), 40)]
for i, chunk in enumerate(chunks):
    lines = [line for case in chunk for line in case]
    lines += [f'say BUILDING_CHUNK_{i}_PASS_IF_NO_FAILURES']
    if i+1 < len(chunks):
        lines += [f'schedule function test:building_{i+1} 1s']
    else:
        lines += [f'say BUILDING_ALL_DONE {len(checks)}']
    (out / f'building_{i}.mcfunction').write_text('\n'.join(lines)+'\n')
(out / 'building_start.mcfunction').write_text('forceload add 96 96 111 111\nfunction test:building_0\n')
print(f'Generated {len(checks)} state checks in {len(chunks)} chunks')
