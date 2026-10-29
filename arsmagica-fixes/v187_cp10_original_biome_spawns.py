#!/usr/bin/env python3
"""CP10 v1.87 – historical-biome targeted real Survival natural spawns.

Mithion EntityManager.initializeSpawns:
- Hecate overworld + double-weight Nether
- Darkling Nether only, groups 4..8
- Earth hills/mountains
- Fire Nether
- Water aquatic biomes
- Mana Elemental overworld except End/Nether
Spawn WEIGHTS are deliberately conservative port-balancing defaults (not
historical Get*SpawnRate config values, yet to be reconstructed in CP13).
Forge 47.4.10 forge:add_spawns biome modifier datapack JSON; all spawns
respect biome/difficulty/safe spawn checks. Modpack-friendly.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v187_cp10_original_biome_spawns.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/generated/data/arsmagicalegacy/forge/biome_modifier"
base.mkdir(parents=True,exist_ok=True)
entries={
 "hecate_overworld":("#minecraft:is_overworld","hecate",3,1,1),
 "hecate_nether":("#minecraft:is_nether","hecate",6,1,2),
 "darkling_nether":("#minecraft:is_nether","darkling",4,4,8),
 "earth_elemental_hills":(["minecraft:stony_peaks",
   "minecraft:jagged_peaks","minecraft:frozen_peaks",
   "minecraft:windswept_hills","minecraft:windswept_gravelly_hills",
   "minecraft:windswept_forest"],"earth_elemental",4,1,2),
 "fire_elemental_nether":("#minecraft:is_nether","fire_elemental",3,1,1),
 "water_elemental_ocean":("#minecraft:is_ocean","water_elemental",4,1,3),
 "water_elemental_river":("#minecraft:is_river","water_elemental",2,1,2),
 "mana_elemental_overworld":("#minecraft:is_overworld","mana_elemental",3,1,1)
}
for name,(biomes,mob,weight,low,high) in entries.items():
 p=base/("cp10_"+name+".json")
 if p.exists():raise RuntimeError("CP10 duplicate biome modifier "+name)
 p.write_text(json.dumps({
     "type":"forge:add_spawns",
     "biomes":biomes,
     "spawners":{"type":"arsmagicalegacy:"+mob,
                 "weight":weight,"minCount":low,"maxCount":high}
 },indent=2)+"\n",encoding="utf-8")
# Original Fire Elemental can spawn in bright Nether: no false
# overworld-style darkness restriction; Water spawns inside water.
handler=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/handler/EventHandler.java"
s=handler.read_text(encoding="utf-8")
for old,new in (
 ('evt.register(AMEntities.FIRE_ELEMENTAL.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);',
  'evt.register(AMEntities.FIRE_ELEMENTAL.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkAnyLightMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);'),
 ('evt.register(AMEntities.WATER_ELEMENTAL.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);',
  'evt.register(AMEntities.WATER_ELEMENTAL.get(), SpawnPlacements.Type.IN_WATER, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);')
):
 if s.count(old)!=1:raise RuntimeError("CP10 spawn placement drift "+old[:90])
 s=s.replace(old,new,1)
handler.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.186")!=1:raise RuntimeError("CP10 v1.87 requires v1.86")
props.write_text(s.replace("mod_version=1.5.0-restored.186","mod_version=1.5.0-restored.187"),encoding="utf-8")
print("CP10 v1.87 eight datapack biome modifiers + Nether Fire and aquatic Water spawn predicates staged; no build")
