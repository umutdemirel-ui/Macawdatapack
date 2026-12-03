$execute if block ~ ~-0.5 ~ $(cleanup_base_id) run return 0
execute if data entity @s data.macaws_unified.top_base run function macaws_unified:engine/maintenance/clear_top with entity @s data.macaws_unified
execute at @s run function macaws_unified:engine/lib/spawn_cleanup_drop with storage macaws_unified:ctx
kill @s
