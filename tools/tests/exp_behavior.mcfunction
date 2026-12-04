function test:expansion_setup
kill @e[type=minecraft:item]
function test:expansion_setup
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.oak_picket_fence
data modify storage macaws_unified:ctx variant_key set value "north=false,south=false,east=false,west=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
setblock 100 0 99 minecraft:oak_fence
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/update_connection
execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{variant_key:"north=true,south=false,east=false,west=false"} run say FAIL_CONNECT_fence
execute if data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{variant_key:"north=true,south=false,east=false,west=false"} run say PASS_CONNECT_fence
setblock 100 0 99 air
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/update_connection
execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{variant_key:"north=false,south=false,east=false,west=false"} run say FAIL_DISCONNECT
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/break/as_display
execute if entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_BREAK_DISPLAY
execute if entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_BREAK_HITBOX
execute unless entity @e[type=minecraft:item,nbt={Item:{components:{"minecraft:custom_data":{macaws_unified:{id:"oak_picket_fence"}}}}}] run say FAIL_DROP_fence
function test:expansion_setup
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.stone_brick_garden_wall
data modify storage macaws_unified:ctx variant_key set value "north=false,south=false,east=false,west=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
setblock 100 0 99 minecraft:stone_brick_wall
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/update_connection
execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{variant_key:"north=true,south=false,east=false,west=false"} run say FAIL_CONNECT_wall
execute if data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{variant_key:"north=true,south=false,east=false,west=false"} run say PASS_CONNECT_wall
setblock 100 0 99 air
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/update_connection
execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{variant_key:"north=false,south=false,east=false,west=false"} run say FAIL_DISCONNECT
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/break/as_display
execute if entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_BREAK_DISPLAY
execute if entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_BREAK_HITBOX
execute unless entity @e[type=minecraft:item,nbt={Item:{components:{"minecraft:custom_data":{macaws_unified:{id:"stone_brick_garden_wall"}}}}}] run say FAIL_DROP_wall
function test:expansion_setup
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.oak_panel_door
data modify storage macaws_unified:ctx variant_key set value "facing=north,open=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/break/as_display
execute unless block 100 0 100 air run say FAIL_DOOR_BREAK_BOTTOM
execute unless block 100 1 100 air run say FAIL_DOOR_BREAK_TOP
execute unless entity @e[type=minecraft:item,nbt={Item:{components:{"minecraft:custom_data":{macaws_unified:{id:"oak_panel_door"}}}}}] run say FAIL_DOOR_DROP
say BEHAVIOR_TEST_DONE
