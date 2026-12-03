$setblock ~ ~-0.5 ~ $(base)
$execute as @e[type=minecraft:interaction,tag=macaws_unified.hitbox,nbt={UUID:$(hitbox)}] run data modify entity @s height set value $(hh)f
$execute at @s positioned ~ ~$(hpy) ~ as @e[type=minecraft:interaction,tag=macaws_unified.hitbox,nbt={UUID:$(hitbox)}] run tp @s ~ ~ ~
