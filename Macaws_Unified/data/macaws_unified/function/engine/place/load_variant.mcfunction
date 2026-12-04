$execute unless data storage macaws_unified:ctx def.variants."$(variant_key)" run setblock ~ ~-0.5 ~ minecraft:air
$execute unless data storage macaws_unified:ctx def.variants."$(variant_key)" run return run function macaws_unified:engine/place/refund
$data modify storage macaws_unified:ctx variant set from storage macaws_unified:ctx def.variants."$(variant_key)"
data modify storage macaws_unified:ctx spawn set from storage macaws_unified:ctx variant
data modify storage macaws_unified:ctx spawn.id set from storage macaws_unified:ctx def.id
data modify storage macaws_unified:ctx spawn.kind set from storage macaws_unified:ctx def.kind
data modify storage macaws_unified:ctx spawn.item set from storage macaws_unified:ctx def.item
data modify storage macaws_unified:ctx spawn.variant_key set from storage macaws_unified:ctx variant_key
function macaws_unified:engine/place/spawn_entity with storage macaws_unified:ctx spawn
function macaws_unified:engine/place/spawn_hitbox with storage macaws_unified:ctx spawn
