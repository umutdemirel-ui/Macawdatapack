# ============================================================
# Macaw's Unified - uninstall
# Removes all spawned entities and restores their base blocks to air.
# Run this before removing the datapack from the world.
# ============================================================
execute as @e[tag=macaws_unified.block] at @s run setblock ~ ~-0.5 ~ minecraft:air
kill @e[tag=macaws_unified.block]
kill @e[tag=macaws_unified.hitbox]
data remove storage macaws_unified:registry *
data remove storage macaws_unified:ctx *
data remove storage macaws_unified:state *
schedule clear macaws_unified:engine/maintenance/cleanup
scoreboard objectives remove macaws_unified.cd
scoreboard objectives remove macaws_unified.tmp
tellraw @a [{"text":"[Macaw's Unified] ","color":"gold"},{"text":"Uninstalled. You can now remove the datapack.","color":"gray"}]