$setblock ~ ~-0.5 ~ $(base)
execute if data storage macaws_unified:ctx spawn.top_base run function macaws_unified:engine/place/spawn_top with storage macaws_unified:ctx spawn
$summon minecraft:item_display ~ ~ ~ {Tags:["macaws_unified.block","macaws_unified.new"],item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"$(model)"}},item_display:"none",transformation:{left_rotation:$(q),right_rotation:[0f,0f,0f,1f],scale:[$(scale)f,$(scale)f,$(scale)f],translation:[$(tx)f,$(ty)f,$(tz)f]},$(extra)}
execute as @e[tag=macaws_unified.new,limit=1,sort=nearest] run function macaws_unified:engine/place/init_display
