# Right-click with a pickaxe toggles the engraved state.
execute unless data storage macaws_unified:ctx held_pickaxe run return 0
execute at @s run playsound minecraft:ui.stonecutter.take_result block @a[distance=..16] ~ ~ ~ 1 1
data modify storage macaws_unified:ctx next_key set from storage macaws_unified:ctx use_def.next
execute if data storage macaws_unified:ctx next_key run function macaws_unified:engine/interact/apply_next