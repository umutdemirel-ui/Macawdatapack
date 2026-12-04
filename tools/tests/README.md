# Isolated-server behavior checks (Java 1.21.11)

Use only a disposable test world: these functions remove all loaded custom
block displays/hitboxes and item drops, and overwrite the area around 100,0,100.

Install the built datapack and copy `*.mcfunction` from this directory into a
separate test datapack at `data/test/function/` (namespace `test`, pack format
94.1). Run `/reload`, then `/function test:exp_behavior` as an operator.

Expected: `PASS_CONNECT_fence`, `PASS_CONNECT_wall`, `BEHAVIOR_TEST_DONE` and
no `FAIL_` lines. Tests call the same runtime functions as placement, neighbor
refresh and breaking; they are not a substitute for real player-packet placement
or a graphical client test. The assertions cover neighbor connect/disconnect,
display/hitbox cleanup, custom drops, and clearing both door carriers.

## Bridge / roof state sweep

Run `python3 tools/tests/generate_building_checks.py /path/to/test/data/test/function`
to generate the test functions in an isolated test datapack. After `/reload`,
run `/function test:building_start`. Expected: `BUILDING_ALL_DONE 681`, no
`FAIL_BUILDING_` lines. The sweep checks all registry states, carrier block,
model data and interaction existence; actual player placement must be tested
separately. It destroys custom entities in all loaded chunks and overwrites
100,0,100. Never use on a production world.

`building_break.mcfunction` checks one sample of each new piece type for carrier,
display/hitbox cleanup and custom drops. It also destroys all loaded custom
block entities/items. Run `/function test:building_break` only in that world.

The `building_place_*` / `building_check_*` pairs are player-packet fixtures for
an operator named `TestBot`; they teleport/clear its inventory and overwrite
299..303,0..4,298..302. They do not send placement packets by themselves. After
setup, look at yaw -90, pitch 45 and send a use-on-top-face packet to 301,1,300,
then run the corresponding check. Expected: `PLAYER_<type>_PASS`. Change the
player name in copies if using another test account.

`door_set_check.mcfunction` clears the inventory of `TestBot`, gives all 14
panel doors, then checks every custom ID/kind across `container.*` slots.
Expected: `DOOR_SET_CHECK_DONE 14`, no `FAIL_DOOR_SET` lines. Requires the
updated `give/doors/give_set` function. Do not run on a real player's inventory.

## Comprehensive door / trapdoor audit

1. Run `python3 tools/tests/door_audit.py` for 183 custom IDs, 2,816 states,
   recipe output identity, door world bounds and explicit UV checks. When the
   original source checkout is available it also compares all 2,704 trapdoor
   model/rotation mappings with upstream blockstates.
2. Generate destructive runtime fixtures with
   `python3 tools/tests/door_audit.py /path/to/test/data/test/function`.
   `/function test:audit_start` covers every state: construction, two toggles,
   break, exactly one matching custom drop, reconstruction, lower-carrier
   deletion, and (doors) separate upper-carrier deletion. Expected:
   `AUDIT_ALL_DONE 2816`, no `FAIL_AUDIT_` records.
3. `/function test:audit_persist_start` preloads the 400..463 test area and waits
   two seconds before constructing one open fixture per type. Do **not** spawn
   the batch in the same tick as loading previously unloaded chunks: selectors
   may not yet see newly spawned entities. Wait for `AUDIT_PERSIST_SETUP_DONE`.
   Reload, then run `audit_persist_check` (toggles every fixture closed through
   its saved hitbox link, checks ID/state and 183 displays + 183 hitboxes).
   Set up again before another check; it expects the initially open state.
   Save/stop/restart the world and repeat the check for a real persistence test.
4. For actual-player packets, generate fixtures with
   `python3 tools/tests/generate_player_audit.py /path/to/test/data/test/function`.
   Install `minecraft-protocol` outside this repository and run
   `node tools/tests/player_audit.js /path/to/player_audit_manifest.json`.
   Requires an isolated offline 1.21.11 test server and operator `auditbot`.
   The runner acknowledges chunk batches and sends actual placement, right
   click and attack packets. It verifies each type's local drop count/ID and
   re-placement. Keep every other player outside the test area so they cannot
   pick up drops. Global item counts are not suitable: unrelated mob drops in
   other loaded chunks can change between packet ticks.
5. Copy `audit_migrate`, `audit_stale_link`, `audit_edge_cases` plus the existing
   `expansion_setup` fixture into the test namespace for focused checks. These
   overwrite the area around 100,0,100 and delete loaded custom entities/items.
6. `watch_server_audit.py LOG BYTE_OFFSET MARKER` records assertion/parse errors.
   A specific Yggdrasil public-key network error is reported separately as an
   external authentication-service error; other server errors still fail it.

Never run the state sweep or packet tests concurrently with each other or with
persistence fixtures: each deletes loaded test entities. Independent whole-
function state sweeps can be scheduled in the same server tick, but player
packet tests span ticks and must run alone. These tools can also be used against
Paper 1.21.11, but that execution has not been performed in this environment.
