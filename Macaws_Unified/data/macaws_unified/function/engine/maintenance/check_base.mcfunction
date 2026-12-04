# Wrapper: resolve entity-owned data before instantiating the macro.
# Never reuse another block's item/base from shared scratch storage.
data remove storage macaws_unified:ctx cleanup_base_id
data remove storage macaws_unified:ctx cleanup_item
data modify storage macaws_unified:ctx cleanup_base_id set from entity @s data.macaws_unified.base_id
execute unless data storage macaws_unified:ctx cleanup_base_id run data modify storage macaws_unified:ctx cleanup_base_id set from entity @s data.macaws_unified.base
data modify storage macaws_unified:ctx cleanup_item set from entity @s data.macaws_unified.item
execute unless data storage macaws_unified:ctx cleanup_base_id run return 0
execute unless data storage macaws_unified:ctx cleanup_item run return 0
function macaws_unified:engine/maintenance/check_base_macro with storage macaws_unified:ctx
