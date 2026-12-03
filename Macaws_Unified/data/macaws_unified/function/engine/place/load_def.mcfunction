# An absent registry ID must not fall back to the previous placement.
data remove storage macaws_unified:ctx def
$data modify storage macaws_unified:ctx def set from storage macaws_unified:registry blocks.$(id)
