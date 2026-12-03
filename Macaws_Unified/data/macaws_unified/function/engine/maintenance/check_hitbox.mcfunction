# Clear scratch UUID: a missing owner must never reuse another block.
data remove storage macaws_unified:ctx cleanup_display
data modify storage macaws_unified:ctx cleanup_display set from entity @s data.macaws_unified.display
execute unless data storage macaws_unified:ctx cleanup_display run return run kill @s
function macaws_unified:engine/maintenance/check_hitbox_macro with storage macaws_unified:ctx
