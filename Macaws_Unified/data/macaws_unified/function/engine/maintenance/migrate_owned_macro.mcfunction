$execute unless data storage macaws_unified:registry blocks.$(id).variants."$(variant_key)" run return 0
data modify storage macaws_unified:ctx use_def set from entity @s data.macaws_unified
$data modify storage macaws_unified:ctx use_def.next set value "$(variant_key)"
$data modify entity @s data.macaws_unified.item set from storage macaws_unified:registry blocks.$(id).item
function macaws_unified:engine/interact/apply_next
