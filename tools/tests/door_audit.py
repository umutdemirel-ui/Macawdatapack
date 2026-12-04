#!/usr/bin/env python3
"""Door/trapdoor audit + destructive isolated-server lifecycle fixture generator.

python3 tools/tests/door_audit.py [test_datapack/data/test/function]
No output argument: static audit only. Never generate/run against a real world.
"""
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / 'Macaws_Unified/data/macaws_unified'
RP = ROOT / 'Macaws_Unified_ResourcePack/assets/macaws_unified'


def entries(family):
    result = []
    for line in (DP / f'function/registry/{family}.mcfunction').read_text().splitlines():
        if ' set value ' not in line:
            continue
        raw = line.split(' set value ', 1)[1]
        raw = re.sub(r'"(?:\\.|[^"\\])*"|(-?\d+(?:\.\d+)?)[fb](?=[,}\]])',
                     lambda m: m[1] if m[1] is not None else m[0], raw)
        result.append(json.loads(raw))
    return result


def static_audit():
    all_entries = entries('doors') + entries('trapdoors')
    assert len(all_entries) == 183
    assert len({e['id'] for e in all_entries}) == 183
    for e in all_entries:
        bid = e['id']
        item = e['item']
        comp = item['components']
        assert comp['minecraft:custom_data']['macaws_unified'] == {'id': bid, 'kind': e['kind']}
        assert item['count'] == 1
        assert comp['minecraft:item_model'] == f'macaws_unified:{bid}'
        for key, v in e['variants'].items():
            assert v['next'] in e['variants'], (bid, key)
            nxt = e['variants'][v['next']]
            assert nxt['next'] == key
            assert v['open_state'] != nxt['open_state']
            # Toggle must retain facing and trapdoor half.
            assert re.search(r'facing=\w+', key)[0] == re.search(r'facing=\w+', v['next'])[0]
            if e['kind'] == 'trapdoor':
                assert re.search(r'half=\w+', key)[0] == re.search(r'half=\w+', v['next'])[0]
            else:
                # Full two-block model, no GUI model aliases or extra Y shift.
                assert v['scale'] == 1 and v['ty'] == 0 and v['hh'] == 2
                model = json.loads((RP / f'items/{v["model"].split(":")[1]}.json').read_text())['model']['model']
                assert model.startswith('macaws_unified:block/'), (bid, key, model)
                geom = json.loads((RP / f'models/{model.split(":")[1]}.json').read_text())['elements']
                for cube in geom:
                    for face in cube['faces'].values():
                        assert 'uv' in face and all(0 <= v <= 16 for v in face['uv']), (bid, key, face)
                low = min(c['from'][1] for c in geom) / 16 - .5 + .5 + v['ty']
                high = max(c['to'][1] for c in geom) / 16 - .5 + .5 + v['ty']
                assert math.isclose(low, 0) and math.isclose(high, 2), (bid, key, low, high)
                assert v['top_base'] == v['base']
    ids = {e['id']: e for e in all_entries}
    recipes = 0
    for family in ('doors', 'trapdoors'):
        for path in (DP / f'recipe/{family}').glob('*.json'):
            result = json.loads(path.read_text())['result']
            comp = result['components']
            custom = comp['minecraft:custom_data']['macaws_unified']
            assert custom['id'] in ids, path
            e = ids[custom['id']]
            assert custom['kind'] == e['kind']
            assert result['id'] == e['item']['id']
            assert comp['minecraft:item_model'] == e['item']['components']['minecraft:item_model']
            recipes += 1
    # Optional upstream comparison; audit remains runnable from the built packs alone.
    import importlib.util
    spec = importlib.util.spec_from_file_location("macaw_build", ROOT / "tools/build.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    source_dir = build.TRAPDOORS / "assets/mcwtrpdoors/blockstates"
    if source_dir.exists():
        checked = 0
        for e in all_entries:
            if e['kind'] != 'trapdoor':
                continue
            raw_states = build.parse_blockstate(source_dir / f"{e['id']}.json")
            assert set(raw_states) == set(e['variants'])
            for key, raw in raw_states.items():
                v = e['variants'][key]
                model = json.loads((RP / f'items/{v["model"].split(":")[1]}.json').read_text())['model']['model']
                assert model == f'macaws_unified:{raw["model_path"]}', (e['id'], key, model)
                q = build.quat_mul(build.blockstate_quat(raw['x'], raw['y']), build.quat_axis('y', 180))
                assert all(abs(a-b) < 0.00001 for a,b in zip(q, v['q'])), (e['id'], key)
                checked += 1
        print(f'Upstream trapdoor model/rotation comparison PASS: {checked} states')
    print(f'Static audit PASS: 183 IDs, {sum(len(e["variants"]) for e in all_entries)} states, {recipes} recipes; door Y bounds 0..2')
    return all_entries


def generate(out, all_entries):
    out.mkdir(parents=True, exist_ok=True)
    clean = ['kill @e[type=minecraft:item_display,tag=macaws_unified.block]',
             'kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]',
             'kill @e[type=minecraft:item]', 'fill 99 0 99 101 3 101 air']
    display = '@e[type=minecraft:item_display,tag=macaws_unified.block,limit=1]'
    hitbox = '@e[type=minecraft:interaction,tag=macaws_unified.hitbox,limit=1]'
    def spawn(e, key):
        return [f'data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.{e["id"]}',
                f'data modify storage macaws_unified:ctx variant_key set value "{key}"',
                'execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx']
    def state(e, key, label):
        v = e['variants'][key]
        result = [f'execute unless data entity {display} data.macaws_unified{{id:"{e["id"]}",variant_key:"{key}",model:"{v["model"]}"}} run say FAIL_AUDIT_STATE {e["id"]} {label} {key}',
                  f'execute unless block 100 0 100 {v["base"]} run say FAIL_AUDIT_BASE {e["id"]} {label} {key}',
                  f'execute unless entity {hitbox} run say FAIL_AUDIT_HITBOX {e["id"]} {label}']
        if e['kind'] == 'door':
            result += [f'execute unless data entity {display} {{item_display:"none",transformation:{{scale:[1f,1f,1f],translation:[0f,0f,0f]}}}} run say FAIL_AUDIT_WORLD_TRANSFORM {e["id"]} {label}']
        if 'top_base' in v:
            result += [f'execute unless block 100 1 100 {v["top_base"]} run say FAIL_AUDIT_TOP {e["id"]} {label}']
        return result
    def gone(e, label):
        return [f'execute if entity {display} run say FAIL_AUDIT_ORPHAN_DISPLAY {e["id"]} {label}',
                f'execute if entity {hitbox} run say FAIL_AUDIT_ORPHAN_HITBOX {e["id"]} {label}',
                f'execute unless block 100 0 100 air run say FAIL_AUDIT_ORPHAN_BASE {e["id"]} {label}'] + (
                [f'execute unless block 100 1 100 air run say FAIL_AUDIT_ORPHAN_TOP {e["id"]} {label}'] if e['kind'] == 'door' else [])
    def drop(e, label):
        return ['scoreboard players set $audit_items macaws_unified.tmp 0',
                'execute as @e[type=minecraft:item] run scoreboard players add $audit_items macaws_unified.tmp 1',
                f'execute unless score $audit_items macaws_unified.tmp matches 1 run say FAIL_AUDIT_DROP_COUNT {e["id"]} {label}',
                f'execute unless entity @e[type=minecraft:item,nbt={{Item:{{id:"{e["item"]["id"]}",count:1,components:{{"minecraft:custom_data":{{macaws_unified:{{id:"{e["id"]}",kind:"{e["kind"]}"}}}}}}}}}}] run say FAIL_AUDIT_DROP_ID {e["id"]} {label}']
    cases = []
    for e in all_entries:
        for key, v in e['variants'].items():
            lines = clean + spawn(e, key) + state(e, key, 'spawn')
            lines += [f'execute as {hitbox} at @s run function macaws_unified:engine/interact/as_hitbox'] + state(e, v['next'], 'toggle1')
            lines += [f'execute as {hitbox} at @s run function macaws_unified:engine/interact/as_hitbox'] + state(e, key, 'toggle2')
            lines += [f'execute as {hitbox} at @s run function macaws_unified:engine/break/as_hitbox'] + gone(e, 'break') + drop(e, 'break')
            lines += ['kill @e[type=minecraft:item]'] + spawn(e, key) + state(e, key, 'replace')
            # Lower carrier deletion and (doors) independent upper deletion.
            for y in ([0, 1] if e['kind'] == 'door' else [0]):
                lines += [f'setblock 100 {y} 100 air',
                          f'execute as {display} at @s run function macaws_unified:engine/maintenance/check_base',
                          'function macaws_unified:engine/maintenance/cleanup']
                lines += gone(e, f'carrier{y}') + drop(e, f'carrier{y}')
                lines += ['kill @e[type=minecraft:item]']
                if y == 0 and e['kind'] == 'door':
                    lines += spawn(e, key)
            cases.append(lines)
    chunks = [cases[i:i+12] for i in range(0, len(cases), 12)]
    for i, chunk in enumerate(chunks):
        lines = [line for case in chunk for line in case]
        lines += [f'say AUDIT_CHUNK_DONE {i}']
        if i+1 < len(chunks):
            lines += [f'schedule function test:audit_{i+1} 1s']
        else:
            lines += [f'say AUDIT_ALL_DONE {len(cases)}']
        (out / f'audit_{i}.mcfunction').write_text('\n'.join(lines)+'\n')
    (out / 'audit_start.mcfunction').write_text('forceload add 96 96 111 111\nfunction test:audit_0\n')
    # Separate persistence fixtures, one open item of every type. Even spacing
    # prevents adjacent blocks or cleanup from masking wrong entity ownership.
    setup = clean + ['forceload add 400 400 463 463']
    verify = []
    for i, e in enumerate(all_entries):
        x, z = 401 + (i % 15) * 4, 401 + (i // 15) * 4
        key = next(k for k in e['variants'] if 'open=true' in k)
        setup += [f'fill {x} 2 {z} {x} 3 {z} air',
                  f'data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.{e["id"]}',
                  f'data modify storage macaws_unified:ctx variant_key set value "{key}"',
                  f'execute positioned {x+.5} 2.5 {z+.5} run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx']
        # Position-local selectors: never allow one ID to satisfy another fixture.
        sel = '@e[type=minecraft:item_display,tag=macaws_unified.block,distance=..0.1,limit=1]'
        verify += [f'execute positioned {x+.5} 2.5 {z+.5} unless data entity {sel} data.macaws_unified{{id:"{e["id"]}",variant_key:"{key}"}} run say FAIL_PERSIST_ID {e["id"]}',
                   f'execute positioned {x+.5} 2.5 {z+.5} as @e[type=minecraft:interaction,tag=macaws_unified.hitbox,distance=..1,limit=1] at @s run function macaws_unified:engine/interact/as_hitbox',
                   f'execute positioned {x+.5} 2.5 {z+.5} unless data entity {sel} data.macaws_unified{{variant_key:"{e["variants"][key]["next"]}"}} run say FAIL_PERSIST_TOGGLE {e["id"]}']
    setup += ['say AUDIT_PERSIST_SETUP_DONE 183']
    verify += ['scoreboard players set $persist_displays macaws_unified.tmp 0',
               'scoreboard players set $persist_hitboxes macaws_unified.tmp 0',
               'execute as @e[type=minecraft:item_display,tag=macaws_unified.block] run scoreboard players add $persist_displays macaws_unified.tmp 1',
               'execute as @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run scoreboard players add $persist_hitboxes macaws_unified.tmp 1',
               'execute unless score $persist_displays macaws_unified.tmp matches 183 run say FAIL_PERSIST_DISPLAY_COUNT',
               'execute unless score $persist_hitboxes macaws_unified.tmp matches 183 run say FAIL_PERSIST_HITBOX_COUNT',
               'say AUDIT_PERSIST_CHECK_DONE 183']
    (out / 'audit_persist_start.mcfunction').write_text('forceload add 400 400 463 463\nschedule function test:audit_persist_setup 2s\n')
    (out / 'audit_persist_setup.mcfunction').write_text('\n'.join(setup)+'\n')
    (out / 'audit_persist_check.mcfunction').write_text('\n'.join(verify)+'\n')
    print(f'Generated {len(cases)} lifecycle cases ({len(chunks)} chunks) + 183 persistence fixtures')


if __name__ == '__main__':
    data = static_audit()
    if len(sys.argv) > 1:
        generate(Path(sys.argv[1]), data)
