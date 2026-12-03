data modify storage macaws_unified:ctx cleanup_base_id set from entity @s data.macaws_unified.base_id
execute unless data storage macaws_unified:ctx cleanup_base_id run data modify storage macaws_unified:ctx cleanup_base_id set from entity @s data.macaws_unified.base
data modify storage macaws_unified:ctx cleanup_item set from entity @s data.macaws_unified.item
$execute if block ~ ~-0.5 ~ $(cleanup_base_id) run return run function macaws_unified:engine/maintenance/check_top_present with entity @s data.macaws_unified
execute if data entity @s data.macaws_unified.top_base run function macaws_unified:engine/maintenance/clear_top with entity @s data.macaws_unified
execute at @s run function macaws_unified:engine/lib/spawn_cleanup_drop with storage macaws_unified:ctx
kill @s
