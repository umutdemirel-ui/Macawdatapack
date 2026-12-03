# Trapdoor open/close: swap to the opposite variant.
data modify storage macaws_unified:ctx next_key set from storage macaws_unified:ctx use_def.next
execute unless data storage macaws_unified:ctx next_key run return 0
execute at @s run playsound minecraft:block.wooden_trapdoor.open block @a[distance=..16] ~ ~ ~ 1 1
function macaws_unified:engine/interact/apply_next