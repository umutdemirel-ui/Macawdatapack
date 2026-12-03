#!/usr/bin/env python3
"""Generate destructive fixtures for player_audit.js in an isolated world."""
import json
from pathlib import Path
import sys
from door_audit import static_audit

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
all_entries = static_audit()
manifest = []
for i, e in enumerate(all_entries):
    bid = e['id']
    manifest.append({'id': bid, 'kind': e['kind'], 'index': i})
    center = 'positioned 301.5 2.5 300.5'
    display = '@e[type=minecraft:item_display,tag=macaws_unified.block,distance=..0.1,limit=1]'
    hitbox = '@e[type=minecraft:interaction,tag=macaws_unified.hitbox,distance=..2,limit=1]'
    def save(stage, lines):
        lines += [f'tellraw @s {{"text":"PA_DONE {i} {stage}"}}']
        (out / f'pa_{i}_{stage}.mcfunction').write_text('\n'.join(lines)+'\n')
    family = 'doors' if e['kind'] == 'door' else 'trapdoors'
    save('setup', [
        'forceload add 288 288 319 319',
        'kill @e[type=minecraft:item_display,tag=macaws_unified.block]',
        'kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]',
        'kill @e[type=minecraft:item]',
        'fill 297 0 298 303 5 302 air',
        'fill 297 0 298 303 0 302 bedrock',
        'setblock 301 1 300 stone',
        'clear @s',
        f'function macaws_unified:give/{family}/{bid}',
        'tp @s 298.5 2 300.5 -90 28.4',
        'gamemode creative @s',
    ])
    for stage, opened in [('placed', False), ('open', True), ('closed', False), ('replaced', False)]:
        lines = [
            f'execute {center} unless data entity {display} data.macaws_unified{{id:"{bid}",open_state:{"1b" if opened else "0b"}}} run say FAIL_PLAYER_STATE {bid} {stage}',
            f'execute {center} unless entity {hitbox} run say FAIL_PLAYER_HITBOX {bid} {stage}',
        ]
        if e['kind'] == 'door':
            base = 'structure_void' if opened else 'barrier'
            for y in (2, 3):
                lines += [f'execute unless block 301 {y} 300 minecraft:{base} run say FAIL_PLAYER_DOOR_CARRIER {bid} {stage} {y}']
        save(stage, lines)
    save('broken', [
        f'execute {center} if entity {display} run say FAIL_PLAYER_ORPHAN {bid}',
        f'execute {center} if entity {hitbox} run say FAIL_PLAYER_ORPHAN_HITBOX {bid}',
        'scoreboard players set $pa_drop macaws_unified.tmp 0',
        'execute positioned 301.5 2.5 300.5 as @e[type=minecraft:item,distance=..3] run scoreboard players add $pa_drop macaws_unified.tmp 1',
        f'execute unless score $pa_drop macaws_unified.tmp matches 1 run say FAIL_PLAYER_DROP_COUNT {bid}',
        'execute unless score $pa_drop macaws_unified.tmp matches 1 positioned 301.5 2.5 300.5 as @e[type=minecraft:item,distance=..3] run data get entity @s Item',
        f'execute positioned 301.5 2.5 300.5 unless entity @e[type=minecraft:item,distance=..3,nbt={{Item:{{id:"{e["item"]["id"]}",count:1,components:{{"minecraft:custom_data":{{macaws_unified:{{id:"{bid}"}}}}}}}}}}] run say FAIL_PLAYER_DROP_ID {bid}',
        'kill @e[type=minecraft:item]',
    ])
(out / 'player_audit_manifest.json').write_text(json.dumps(manifest))
print(f'Player fixtures: {len(manifest)} types')
