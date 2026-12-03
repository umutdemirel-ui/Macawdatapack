$execute positioned ~ ~-0.5 ~ run summon minecraft:interaction ~ ~$(hy) ~ {Tags:["macaws_unified.hitbox","macaws_unified.newhitbox"],width:1.0f,height:$(hh)f,response:1b,data:{macaws_unified:{id:"$(id)",display:$(display)}}}
execute as @e[tag=macaws_unified.newhitbox,limit=1,sort=nearest] run function macaws_unified:engine/place/init_hitbox with storage macaws_unified:ctx spawn
