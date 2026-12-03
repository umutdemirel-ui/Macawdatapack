# Make sure the ray actually hit the vanilla block our item places.
$execute unless block ~ ~-0.5 ~ $(placed_block) run return run function macaws_unified:engine/place/refund
function macaws_unified:engine/place/detect_state