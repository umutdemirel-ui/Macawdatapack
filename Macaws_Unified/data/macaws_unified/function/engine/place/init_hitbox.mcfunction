# Runs as the freshly summoned interaction hitbox.
data modify entity @s data.macaws_unified.display set from storage macaws_unified:ctx spawn.display
data modify storage macaws_unified:ctx spawn.hitbox set from entity @s UUID
$execute as @e[type=minecraft:item_display,tag=macaws_unified.block,nbt={UUID:$(display)}] run data modify entity @s data.macaws_unified.hitbox set from storage macaws_unified:ctx spawn.hitbox
tag @s remove macaws_unified.newhitbox
