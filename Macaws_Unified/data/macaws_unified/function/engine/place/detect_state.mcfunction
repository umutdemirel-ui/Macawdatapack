data modify storage macaws_unified:ctx variant_key set value "default"
execute if data storage macaws_unified:ctx def{kind:"slab"} run function macaws_unified:engine/place/state/slab
execute if data storage macaws_unified:ctx def{kind:"stairs"} run function macaws_unified:engine/place/state/dispatch with storage macaws_unified:ctx def
execute if data storage macaws_unified:ctx def{kind:"trapdoor"} run function macaws_unified:engine/place/state/dispatch with storage macaws_unified:ctx def
execute if data storage macaws_unified:ctx def{kind:"engraved"} run data modify storage macaws_unified:ctx variant_key set value "engraved=false"
execute if data storage macaws_unified:ctx def{kind:"flattened"} run data modify storage macaws_unified:ctx variant_key set value "flattened=false"
execute if data storage macaws_unified:ctx def{kind:"path"} run function macaws_unified:engine/place/state/facing
execute if data storage macaws_unified:ctx def{kind:"paving"} run function macaws_unified:engine/place/state/facing
execute if data storage macaws_unified:ctx def{kind:"door"} run function macaws_unified:engine/place/state/door
execute if data storage macaws_unified:ctx def{kind:"fence"} run function macaws_unified:engine/place/state/connect_fence
execute if data storage macaws_unified:ctx def{kind:"wall"} run function macaws_unified:engine/place/state/connect_wall
function macaws_unified:engine/place/load_variant with storage macaws_unified:ctx
