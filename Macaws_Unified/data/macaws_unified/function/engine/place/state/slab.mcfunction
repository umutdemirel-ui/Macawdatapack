data modify storage macaws_unified:ctx variant_key set value "type=bottom"
execute if block ~ ~-0.5 ~ minecraft:petrified_oak_slab[type=top] run data modify storage macaws_unified:ctx variant_key set value "type=top"
execute if block ~ ~-0.5 ~ minecraft:petrified_oak_slab[type=double] run data modify storage macaws_unified:ctx variant_key set value "type=double"