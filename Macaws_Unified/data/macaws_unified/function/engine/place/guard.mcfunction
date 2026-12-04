# Make sure the ray actually hit the vanilla block our item places.
$execute unless block ~ ~-0.5 ~ $(placed_block) run return run function macaws_unified:engine/place/refund
# Doors occupy two blocks. Refuse to replace a solid block above the target.
execute if data storage macaws_unified:ctx def{kind:"door"} unless block ~ ~0.5 ~ #minecraft:air run setblock ~ ~-0.5 ~ minecraft:air
execute if data storage macaws_unified:ctx def{kind:"door"} unless block ~ ~0.5 ~ #minecraft:air run return run function macaws_unified:engine/place/refund
function macaws_unified:engine/place/detect_state
