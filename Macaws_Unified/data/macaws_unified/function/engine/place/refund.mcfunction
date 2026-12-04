# Placement could not be converted (unexpected block or missing variant).
# Return the custom item so the player is not left out of pocket.
data modify storage macaws_unified:ctx drop set from storage macaws_unified:ctx def.item
execute at @s run function macaws_unified:engine/lib/give_drop with storage macaws_unified:ctx
