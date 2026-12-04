clear TestBot
execute as TestBot run function macaws_unified:give/doors/give_set
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"oak_panel_door",kind:"door"}}] run say FAIL_DOOR_SET oak_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"spruce_panel_door",kind:"door"}}] run say FAIL_DOOR_SET spruce_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"birch_panel_door",kind:"door"}}] run say FAIL_DOOR_SET birch_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"jungle_panel_door",kind:"door"}}] run say FAIL_DOOR_SET jungle_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"acacia_panel_door",kind:"door"}}] run say FAIL_DOOR_SET acacia_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"dark_oak_panel_door",kind:"door"}}] run say FAIL_DOOR_SET dark_oak_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"mangrove_panel_door",kind:"door"}}] run say FAIL_DOOR_SET mangrove_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"cherry_panel_door",kind:"door"}}] run say FAIL_DOOR_SET cherry_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"bamboo_panel_door",kind:"door"}}] run say FAIL_DOOR_SET bamboo_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"crimson_panel_door",kind:"door"}}] run say FAIL_DOOR_SET crimson_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"warped_panel_door",kind:"door"}}] run say FAIL_DOOR_SET warped_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"pale_oak_panel_door",kind:"door"}}] run say FAIL_DOOR_SET pale_oak_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"iron_panel_door",kind:"door"}}] run say FAIL_DOOR_SET iron_panel_door
execute unless items entity TestBot container.* *[minecraft:custom_data~{macaws_unified:{id:"glass_panel_door",kind:"door"}}] run say FAIL_DOOR_SET glass_panel_door
say DOOR_SET_CHECK_DONE 14
