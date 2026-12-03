data modify storage macaws_unified:ctx cleanup_base_id set from entity @s data.macaws_unified.base_id
execute unless data storage macaws_unified:ctx cleanup_base_id run data modify storage macaws_unified:ctx cleanup_base_id set from entity @s data.macaws_unified.base
data modify storage macaws_unified:ctx cleanup_item set from entity @s data.macaws_unified.item
function macaws_unified:engine/maintenance/check_base_macro with storage macaws_unified:ctx