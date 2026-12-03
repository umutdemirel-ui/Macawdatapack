# Destructive edge checks; isolated test world only, needs test:expansion_setup.
function test:expansion_setup
kill @e[type=minecraft:item]
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.oak_panel_door
data modify storage macaws_unified:ctx variant_key set value "facing=north,open=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
# Do not erase a replacement block when the door is cleaned up.
setblock 100 1 100 diamond_block
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/check_base
function macaws_unified:engine/maintenance/cleanup
execute unless block 100 1 100 diamond_block run say FAIL_EDGE_REPLACEMENT_ERASED
execute unless block 100 0 100 air run say FAIL_EDGE_LOWER_RETAINED
execute if entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_EDGE_DISPLAY_RETAINED
execute if entity @e[type=minecraft:interaction,tag=macaws_unified.hitbox] run say FAIL_EDGE_HITBOX_RETAINED
execute unless entity @e[type=minecraft:item,nbt={Item:{count:1,components:{"minecraft:custom_data":{macaws_unified:{id:"oak_panel_door"}}}}}] run say FAIL_EDGE_DOOR_DROP
# An unknown registry entry cannot reuse a previous definition.
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.oak_panel_door
function macaws_unified:engine/place/load_def {id:"audit_nonexistent_id"}
execute if data storage macaws_unified:ctx def run say FAIL_EDGE_STALE_REGISTRY
function test:expansion_setup
kill @e[type=minecraft:item]
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.acacia_bamboo_trapdoor
data modify storage macaws_unified:ctx variant_key set value "facing=east,half=bottom,open=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
data modify storage macaws_unified:ctx use_display set from entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] UUID
data modify storage macaws_unified:ctx cleanup_display set from entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] UUID
summon interaction 104 0 100 {Tags:["audit.corrupt","macaws_unified.hitbox"],width:1f,height:1f}
execute as @e[type=minecraft:interaction,tag=audit.corrupt] at @s run function macaws_unified:engine/interact/as_hitbox
execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{open_state:0b} run say FAIL_EDGE_STALE_INTERACT
execute as @e[type=minecraft:interaction,tag=audit.corrupt] at @s run function macaws_unified:engine/maintenance/check_hitbox
execute if entity @e[tag=audit.corrupt] run say FAIL_EDGE_ORPHAN_HITBOX
execute unless entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_EDGE_OWNER_DESTROYED
say AUDIT_EDGE_DONE
