kill @e[type=minecraft:item_display,tag=macaws_unified.block]
kill @e[type=minecraft:interaction,tag=macaws_unified.hitbox]
fill 299 0 298 303 4 302 air
setblock 301 1 300 stone
clear TestBot
execute as TestBot run function macaws_unified:give/roofs/deepslate_tile_roof_stairs
data merge entity TestBot {SelectedItemSlot:0}
tp TestBot 300.5 2 300.5 -90 45
gamemode creative TestBot
