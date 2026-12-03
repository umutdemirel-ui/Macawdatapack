execute on target unless entity @s[tag=macaws_unified.actor] run return 0
execute on target if predicate macaws_unified:holding_pickaxe run data modify storage macaws_unified:ctx held_pickaxe set value 1b
execute on target if predicate macaws_unified:holding_shovel run data modify storage macaws_unified:ctx held_shovel set value 1b
data remove entity @s interaction
function macaws_unified:engine/interact/as_hitbox
