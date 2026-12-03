function test:expansion_setup
kill @e[type=minecraft:item]
data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.oak_panel_door
data modify storage macaws_unified:ctx variant_key set value "facing=north,open=false"
execute positioned 100.5 0.5 100.5 run function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
data remove entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified.runtime_version
data modify entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] transformation.translation set value [0f,0.5f,0f]
data modify storage test:audit uuid set from entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] UUID
execute as @e[type=minecraft:item_display,tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/check_base
execute unless data entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] data.macaws_unified{runtime_version:2,ty:0f} run say FAIL_MIGRATE_VERSION
execute store success score $uuid_changed macaws_unified.tmp run data modify storage test:audit uuid set from entity @e[type=minecraft:item_display,tag=macaws_unified.block,limit=1] UUID
execute if score $uuid_changed macaws_unified.tmp matches 1 run say FAIL_MIGRATE_UUID
execute unless block 100 0 100 barrier run say FAIL_MIGRATE_LOWER
execute unless block 100 1 100 barrier run say FAIL_MIGRATE_UPPER
say AUDIT_MIGRATE_DONE
