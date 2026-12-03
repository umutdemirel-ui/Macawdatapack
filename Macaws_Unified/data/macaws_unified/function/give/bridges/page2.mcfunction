tellraw @s [{"text":"=== Bridges (2/2) ===","color":"gold","bold":true}]
tellraw @s {"text": "Spruce Bridge Deck", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/function macaws_unified:give/bridges/spruce_bridge_deck"}, "hoverEvent": {"action": "show_text", "contents": "Click to give"}}
tellraw @s {"text": "Warped Bridge Deck", "color": "yellow", "clickEvent": {"action": "run_command", "value": "/function macaws_unified:give/bridges/warped_bridge_deck"}, "hoverEvent": {"action": "show_text", "contents": "Click to give"}}
tellraw @s [{"text": "[Prev]", "color": "aqua", "clickEvent": {"action": "run_command", "value": "/function macaws_unified:give/bridges/page1"}}]
