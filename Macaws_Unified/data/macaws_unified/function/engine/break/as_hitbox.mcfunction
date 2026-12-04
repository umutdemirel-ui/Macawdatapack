# Clear scratch UUID: a missing owner must never reuse another block.
data remove storage macaws_unified:ctx break_display
data modify storage macaws_unified:ctx break_display set from entity @s data.macaws_unified.display
execute if data storage macaws_unified:ctx break_display run function macaws_unified:engine/break/with_display with storage macaws_unified:ctx
kill @s
