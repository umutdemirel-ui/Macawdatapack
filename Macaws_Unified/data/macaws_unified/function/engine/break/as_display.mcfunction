# Entity-owned data only; do not inherit a previous display's hitbox UUID.
data remove storage macaws_unified:ctx break_def
data remove storage macaws_unified:ctx break_hitbox
data modify storage macaws_unified:ctx break_def set from entity @s data.macaws_unified
data modify storage macaws_unified:ctx break_hitbox set from entity @s data.macaws_unified.hitbox
execute if data storage macaws_unified:ctx break_hitbox run function macaws_unified:engine/break/kill_hitbox with storage macaws_unified:ctx
execute at @s run function macaws_unified:engine/lib/spawn_drop with storage macaws_unified:ctx break_def
execute if data entity @s data.macaws_unified.top_base run function macaws_unified:engine/maintenance/clear_top with entity @s data.macaws_unified
setblock ~ ~-0.5 ~ minecraft:air
kill @s
