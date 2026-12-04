tellraw @s [{"text":"=== Bridges (2/2) ===","color":"gold","bold":true}]
tellraw @s {"text": "Spruce Bridge Deck", "color": "yellow", "click_event": {"action": "run_command", "command": "/function macaws_unified:give/bridges/spruce_bridge_deck"}, "hover_event": {"action": "show_text", "value": "Click to give"}}
tellraw @s {"text": "Warped Bridge Deck", "color": "yellow", "click_event": {"action": "run_command", "command": "/function macaws_unified:give/bridges/warped_bridge_deck"}, "hover_event": {"action": "show_text", "value": "Click to give"}}
tellraw @s [{"text": "[Prev]", "color": "aqua", "click_event": {"action": "run_command", "command": "/function macaws_unified:give/bridges/page1"}}]
