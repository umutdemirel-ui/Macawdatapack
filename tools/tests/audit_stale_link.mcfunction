function test:expansion_setup
kill @e[type=minecraft:item]
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.acacia_bamboo_trapdoor
data modify storage macaws_unified:ctx variant_key set value "facing=east,half=bottom,open=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
data modify storage macaws_unified:ctx break_display set from entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] UUID
summon interaction 104 0 100 {Tags:["audit.corrupt","macaws_unified.hitbox"],width:1f,height:1f}
execute as @e[type=minecraft:interaction,tag=audit.corrupt] at @s run function macaws_unified:engine/break/as_hitbox
execute unless entity @e[type=minecraft:item_display,tag=macaws_unified.block] run say FAIL_STALE_LINK_BROKE_OTHER_BLOCK
execute if entity @e[type=minecraft:item] run say FAIL_STALE_LINK_DROP
say AUDIT_STALE_LINK_DONE
