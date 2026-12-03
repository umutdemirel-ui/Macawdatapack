# Only intact doors/trapdoors enter here. Preserve entity UUID ownership.
execute if data entity @s data.macaws_unified{runtime_version:2} run return 0
execute unless data entity @s data.macaws_unified{kind:"door"} unless data entity @s data.macaws_unified{kind:"trapdoor"} run return 0
function macaws_unified:engine/maintenance/migrate_owned_macro with entity @s data.macaws_unified
