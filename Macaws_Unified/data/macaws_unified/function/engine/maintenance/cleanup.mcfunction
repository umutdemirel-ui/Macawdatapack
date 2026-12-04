# Low-frequency consistency sweep. No per-tick work.
execute as @e[tag=macaws_unified.block] at @s run function macaws_unified:engine/maintenance/check_base
execute as @e[tag=macaws_unified.hitbox] at @s run function macaws_unified:engine/maintenance/check_hitbox
schedule function macaws_unified:engine/maintenance/cleanup 10s