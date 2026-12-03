# Doors face the player's horizontal look direction and start closed.
execute store result score $yaw macaws_unified.tmp run data get entity @s Rotation[0] 10
scoreboard players set $dir macaws_unified.tmp 0
execute if score $yaw macaws_unified.tmp matches 450..1349 run scoreboard players set $dir macaws_unified.tmp 1
execute if score $yaw macaws_unified.tmp matches 1350..1800 run scoreboard players set $dir macaws_unified.tmp 2
execute if score $yaw macaws_unified.tmp matches -1800..-1351 run scoreboard players set $dir macaws_unified.tmp 2
execute if score $yaw macaws_unified.tmp matches -1350..-451 run scoreboard players set $dir macaws_unified.tmp 3
data modify storage macaws_unified:ctx variant_key set value "facing=south,open=false"
execute if score $dir macaws_unified.tmp matches 1 run data modify storage macaws_unified:ctx variant_key set value "facing=west,open=false"
execute if score $dir macaws_unified.tmp matches 2 run data modify storage macaws_unified:ctx variant_key set value "facing=north,open=false"
execute if score $dir macaws_unified.tmp matches 3 run data modify storage macaws_unified:ctx variant_key set value "facing=east,open=false"
