# Low-frequency neighbour refresh for fences and walls. No per-tick loop.
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s if data entity @s data.macaws_unified{kind:"fence"} run function macaws_unified:engine/maintenance/update_connection
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s if data entity @s data.macaws_unified{kind:"wall"} run function macaws_unified:engine/maintenance/update_connection
schedule function macaws_unified:engine/maintenance/connections 1s
