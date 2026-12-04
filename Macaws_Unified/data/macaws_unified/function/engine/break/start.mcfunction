advancement revoke @s only macaws_unified:engine/left_click
# Runs as the player who attacked the interaction hitbox.
tag @s add macaws_unified.actor
execute as @e[type=minecraft:interaction,tag=macaws_unified.hitbox,distance=..8,nbt={attack:{}}] at @s run function macaws_unified:engine/break/check_attacker
tag @s remove macaws_unified.actor