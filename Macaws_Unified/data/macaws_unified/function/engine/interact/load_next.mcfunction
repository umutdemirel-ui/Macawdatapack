$execute unless data storage macaws_unified:registry blocks.$(id).variants."$(next)" run return 0
$data modify storage macaws_unified:ctx transform set from storage macaws_unified:registry blocks.$(id).variants."$(next)"
data modify storage macaws_unified:ctx use_def.variant_key set from storage macaws_unified:ctx use_def.next
