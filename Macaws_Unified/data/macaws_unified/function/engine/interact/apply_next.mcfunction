data remove storage macaws_unified:ctx transform
function macaws_unified:engine/interact/load_next with storage macaws_unified:ctx use_def
execute unless data storage macaws_unified:ctx transform run return 0
data modify entity @s data.macaws_unified.variant_key set from storage macaws_unified:ctx use_def.variant_key
# Merge the new variant (model, base, hitbox metrics) into the display's data.
data modify entity @s data.macaws_unified merge from storage macaws_unified:ctx transform
function macaws_unified:engine/lib/apply_transform with storage macaws_unified:ctx transform
data modify storage macaws_unified:ctx transform.hitbox set from entity @s data.macaws_unified.hitbox
execute if data storage macaws_unified:ctx transform.hitbox run function macaws_unified:engine/interact/update_block with storage macaws_unified:ctx transform
