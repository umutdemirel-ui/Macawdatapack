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
