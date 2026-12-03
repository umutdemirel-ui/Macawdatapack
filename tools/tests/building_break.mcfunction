kill @e[type=minecraft:item_display,tag=macaws_unified.block]
kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]
kill @e[type=minecraft:item]
setblock 100 0 100 air
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.oak_bridge_deck
data modify storage macaws_unified:ctx variant_key set value "type=bottom"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/break/as_display
execute unless block 100 0 100 air run say FAIL_BUILDING_BREAK_BASE
execute if entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_BUILDING_BREAK_DISPLAY
execute if entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_BUILDING_BREAK_HITBOX
execute unless entity @e[type=minecraft:item,nbt={Item:{components:{"minecraft:custom_data":{macaws_unified:{id:"oak_bridge_deck"}}}}}] run say FAIL_BUILDING_DROP oak_bridge_deck
kill @e[type=minecraft:item_display,tag=macaws_unified.block]
kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]
kill @e[type=minecraft:item]
setblock 100 0 100 air
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.brick_roof_eave
data modify storage macaws_unified:ctx variant_key set value "type=top"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/break/as_display
execute unless block 100 0 100 air run say FAIL_BUILDING_BREAK_BASE
execute if entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_BUILDING_BREAK_DISPLAY
execute if entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_BUILDING_BREAK_HITBOX
execute unless entity @e[type=minecraft:item,nbt={Item:{components:{"minecraft:custom_data":{macaws_unified:{id:"brick_roof_eave"}}}}}] run say FAIL_BUILDING_DROP brick_roof_eave
kill @e[type=minecraft:item_display,tag=macaws_unified.block]
kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]
kill @e[type=minecraft:item]
setblock 100 0 100 air
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.deepslate_tile_roof_stairs
data modify storage macaws_unified:ctx variant_key set value "facing=east,half=bottom,shape=straight"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/break/as_display
execute unless block 100 0 100 air run say FAIL_BUILDING_BREAK_BASE
execute if entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_BUILDING_BREAK_DISPLAY
execute if entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_BUILDING_BREAK_HITBOX
execute unless entity @e[type=minecraft:item,nbt={Item:{components:{"minecraft:custom_data":{macaws_unified:{id:"deepslate_tile_roof_stairs"}}}}}] run say FAIL_BUILDING_DROP deepslate_tile_roof_stairs
say BUILDING_BREAK_DONE
