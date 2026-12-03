$execute if block ~ ~-0.5 ~ $(cleanup_base_id) run return 0
execute at @s run function macaws_unified:engine/lib/spawn_cleanup_drop with storage macaws_unified:ctx
kill @s
