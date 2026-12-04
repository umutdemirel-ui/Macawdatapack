# Trapdoors and doors swap to the opposite state.
data modify storage macaws_unified:ctx next_key set from storage macaws_unified:ctx use_def.next
execute unless data storage macaws_unified:ctx next_key run return 0
execute unless data storage macaws_unified:ctx use_def{kind:"door"} at @s unless data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.wooden_trapdoor.open block @a[distance=..16] ~ ~ ~ 1 1
execute unless data storage macaws_unified:ctx use_def{kind:"door"} at @s if data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.wooden_trapdoor.close block @a[distance=..16] ~ ~ ~ 1 1
execute if data storage macaws_unified:ctx use_def{kind:"door",id:"iron_panel_door"} at @s unless data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.iron_door.open block @a[distance=..16] ~ ~ ~ 1 1
execute if data storage macaws_unified:ctx use_def{kind:"door",id:"iron_panel_door"} at @s if data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.iron_door.close block @a[distance=..16] ~ ~ ~ 1 1
execute if data storage macaws_unified:ctx use_def{kind:"door",id:"glass_panel_door"} at @s unless data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.iron_door.open block @a[distance=..16] ~ ~ ~ 1 1
execute if data storage macaws_unified:ctx use_def{kind:"door",id:"glass_panel_door"} at @s if data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.iron_door.close block @a[distance=..16] ~ ~ ~ 1 1
execute if data storage macaws_unified:ctx use_def{kind:"door"} unless data storage macaws_unified:ctx use_def{id:"iron_panel_door"} unless data storage macaws_unified:ctx use_def{id:"glass_panel_door"} at @s unless data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.wooden_door.open block @a[distance=..16] ~ ~ ~ 1 1
execute if data storage macaws_unified:ctx use_def{kind:"door"} unless data storage macaws_unified:ctx use_def{id:"iron_panel_door"} unless data storage macaws_unified:ctx use_def{id:"glass_panel_door"} at @s if data storage macaws_unified:ctx use_def{open_state:1b} run playsound minecraft:block.wooden_door.close block @a[distance=..16] ~ ~ ~ 1 1
function macaws_unified:engine/interact/apply_next
