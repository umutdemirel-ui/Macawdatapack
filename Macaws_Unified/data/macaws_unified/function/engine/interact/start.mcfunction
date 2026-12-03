advancement revoke @s only macaws_unified:engine/right_click
# Runs as the player who right-clicked the interaction hitbox.
tag @s add macaws_unified.actor
data remove storage macaws_unified:ctx held_pickaxe
data remove storage macaws_unified:ctx held_shovel
execute as @e[type=minecraft:interaction,tag=macaws_unified.hitbox,distance=..8,nbt={interaction:{}}] at @s run function macaws_unified:engine/interact/check_target
tag @s remove macaws_unified.actor
