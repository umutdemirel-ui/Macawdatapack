data modify storage macaws_unified:ctx use_def set from entity @s data.macaws_unified
data modify storage macaws_unified:ctx use_variant set from entity @s data.macaws_unified.variant_key
execute if data storage macaws_unified:ctx use_def{kind:"trapdoor"} run function macaws_unified:engine/interact/toggle
execute if data storage macaws_unified:ctx use_def{kind:"engraved"} run function macaws_unified:engine/interact/engrave
execute if data storage macaws_unified:ctx use_def{kind:"flattened"} run function macaws_unified:engine/interact/flatten
execute if data storage macaws_unified:ctx use_def{kind:"door"} run function macaws_unified:engine/interact/toggle
