# Called by a per-block advancement reward, as the placing player.
function macaws_unified:engine/place/load_def with storage macaws_unified:ctx place
execute unless data storage macaws_unified:ctx def.id run return 0
scoreboard players set $ray macaws_unified.tmp 0
execute anchored eyes positioned ^ ^ ^0.2 run function macaws_unified:engine/place/ray