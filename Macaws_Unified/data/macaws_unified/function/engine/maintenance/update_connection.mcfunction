# Refresh one fence/wall display after a neighbouring block changes.
data modify storage macaws_unified:ctx conn_old set from entity @s data.macaws_unified.variant_key
execute if data entity @s data.macaws_unified{kind:"fence"} run function macaws_unified:engine/place/state/connect_fence
execute if data entity @s data.macaws_unified{kind:"wall"} run function macaws_unified:engine/place/state/connect_wall
data modify storage macaws_unified:ctx conn_new set from storage macaws_unified:ctx variant_key
execute store success score $conn_changed macaws_unified.tmp run data modify storage macaws_unified:ctx conn_old set from storage macaws_unified:ctx conn_new
execute unless score $conn_changed macaws_unified.tmp matches 1 run return 0
data modify storage macaws_unified:ctx use_def set from entity @s data.macaws_unified
data modify storage macaws_unified:ctx use_def.next set from storage macaws_unified:ctx conn_new
function macaws_unified:engine/interact/apply_next
