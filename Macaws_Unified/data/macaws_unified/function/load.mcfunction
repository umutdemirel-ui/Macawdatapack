# ============================================================
# Macaw's Unified - load
# Runs on world load and /reload. No tick loop is used.
# ============================================================
scoreboard objectives add macaws_unified.cd dummy
scoreboard objectives add macaws_unified.tmp dummy

# Rebuild the block registry in storage (data only, no entities).
function macaws_unified:registry/paths
function macaws_unified:registry/trapdoors
function macaws_unified:registry/doors
function macaws_unified:registry/fences
function macaws_unified:registry/walls
function macaws_unified:registry/bridges
function macaws_unified:registry/roofs

# Low-frequency maintenance: carrier cleanup and fence/wall neighbour updates.
schedule clear macaws_unified:engine/maintenance/cleanup
schedule function macaws_unified:engine/maintenance/cleanup 10s
schedule clear macaws_unified:engine/maintenance/connections
schedule function macaws_unified:engine/maintenance/connections 1s

execute unless data storage macaws_unified:state loaded run tellraw @a [{"text":"[Macaw's Unified] ","color":"gold"},{"text":"Loaded for Minecraft 1.21.11. ","color":"gray"},{"text":"Browse items","color":"yellow","underlined":true,"click_event":{"action":"run_command","command":"/function macaws_unified:give/all"},"hover_event":{"action":"show_text","value":"/function macaws_unified:give/all"}}]
execute unless data storage macaws_unified:state loaded run data modify storage macaws_unified:state loaded set value 1b
execute unless data storage macaws_unified:state noticed_rp run tellraw @a [{"text":"[Macaw's Unified] ","color":"gold"},{"text":"The companion resource pack is required for custom models.","color":"gray"}]
execute unless data storage macaws_unified:state noticed_rp run data modify storage macaws_unified:state noticed_rp set value 1b
