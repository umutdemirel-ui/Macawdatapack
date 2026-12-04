# Fences connect to other fences and fence gates, matching vanilla rules.
scoreboard players set $conn macaws_unified.tmp 0
execute if block ~ ~ ~-1 #macaws_unified:fence_connectable run scoreboard players add $conn macaws_unified.tmp 1
execute if block ~ ~ ~1 #macaws_unified:fence_connectable run scoreboard players add $conn macaws_unified.tmp 2
execute if block ~1 ~ ~ #macaws_unified:fence_connectable run scoreboard players add $conn macaws_unified.tmp 4
execute if block ~-1 ~ ~ #macaws_unified:fence_connectable run scoreboard players add $conn macaws_unified.tmp 8
function macaws_unified:engine/place/state/connect_finish
