# Remove a door's upper carrier only if it is still the expected block.
$execute if block ~ ~0.5 ~ $(top_base) run setblock ~ ~0.5 ~ minecraft:air
