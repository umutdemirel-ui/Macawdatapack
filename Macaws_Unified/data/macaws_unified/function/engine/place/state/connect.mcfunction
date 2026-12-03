# Dispatch to the connection rules for this custom block family.
execute if data storage macaws_unified:ctx def{kind:"fence"} run function macaws_unified:engine/place/state/connect_fence
execute if data storage macaws_unified:ctx def{kind:"wall"} run function macaws_unified:engine/place/state/connect_wall
