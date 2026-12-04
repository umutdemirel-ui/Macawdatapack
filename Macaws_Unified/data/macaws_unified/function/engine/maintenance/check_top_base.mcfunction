$execute if block ~ ~0.5 ~ $(top_base) run return run function macaws_unified:engine/maintenance/migrate_owned
$execute if block ~ ~-0.5 ~ $(base_id) run setblock ~ ~-0.5 ~ minecraft:air
execute at @s run function macaws_unified:engine/lib/spawn_cleanup_drop with storage macaws_unified:ctx
kill @s
