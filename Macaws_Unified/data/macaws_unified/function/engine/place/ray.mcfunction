# Short ray from the player's eyes to the block that was just placed.
execute if score $ray macaws_unified.tmp matches 61.. run return 0
execute if block ~ ~ ~ #macaws_unified:ray_pass run scoreboard players add $ray macaws_unified.tmp 1
execute if block ~ ~ ~ #macaws_unified:ray_pass positioned ^ ^ ^0.1 run return run function macaws_unified:engine/place/ray
execute align xyz positioned ~0.5 ~0.5 ~0.5 run function macaws_unified:engine/place/at_block