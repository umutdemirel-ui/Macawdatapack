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
