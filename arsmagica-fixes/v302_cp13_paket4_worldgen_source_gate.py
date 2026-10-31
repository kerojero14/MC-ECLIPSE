#!/usr/bin/env python3
"""CP13 Päckchen 4 v3.02: strict SOURCE gate for 1/35 huge Witchwood
with historic 64-Aum-attempt conditional decoration, and 45 Forge
GameTests in the main runnable source. Neither a Forge compile nor a
Minecraft worldgen frequency test. Does not mark CP13 runtime DONE.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v302_cp13_paket4_worldgen_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy"
feature=(src/"common/level/EclipseRareWitchwoodAumFeature.java").read_text(encoding="utf-8")
registry=(src/"common/init/AMFeatures.java").read_text(encoding="utf-8")
blockreg=(src/"common/init/AMBlocks.java").read_text(encoding="utf-8")
rare=json.loads((data/"worldgen/placed_feature/witchwood_rare_giant.json").read_text(encoding="utf-8"))
configured=json.loads((data/"worldgen/configured_feature/witchwood_rare_giant_dressed.json").read_text(encoding="utf-8"))
modifier=json.loads((data/"forge/biome_modifier/witchwood_rare_giant.json").read_text(encoding="utf-8"))
mainTests=sorted((src/"test").glob("EclipseCP13*GameTests.java"))
testCount=sum(p.read_text(encoding="utf-8").count("@GameTest(") for p in mainTests)
newTest=(src/"test/EclipseCP13GiantAumGameTests.java").read_text(encoding="utf-8")
props=root/"gradle.properties"
version=props.read_text(encoding="utf-8")
checks={
 "v301_version_applied":version.count("mod_version=1.5.0-restored.301")==1,
 "correct_unique_decorator_feature_type":registry.count('FEATURES.register("rare_witchwood_aum"')==1 and configured=={
     "type":"arsmagicalegacy:rare_witchwood_aum","config":{}},
 "original_1_in_35_scattered_giant_preserved":rare["feature"]=="arsmagicalegacy:witchwood_rare_giant_dressed"
     and rare["placement"][0]=={"type":"minecraft:rarity_filter","chance":35}
     and modifier["features"]=="arsmagicalegacy:witchwood_rare_giant",
 "conditional_only_after_actual_giant_success":all(s in feature for s in (
     '"arsmagicalegacy","witchwood_tree"',
     'giant.place(world,ctx.chunkGenerator(),ctx.random(),origin)',
     'if(giant==null || !giant.place(')),
 "original_javap_64_aum_attempts":all(s in feature for s in (
     "DECORATION_ATTEMPTS=64",
     "nextInt(8)-ctx.random().nextInt(8)",
     "nextInt(4)-ctx.random().nextInt(4)",
     "n<DECORATION_ATTEMPTS")),
 "no_adjacent_chunk_flower_placements":all(s in feature for s in (
     "chunkX=origin.getX()>>4", "chunkZ=origin.getZ()>>4",
     "(x>>4)!=chunkX || (z>>4)!=chunkZ")),
 "real_arsmagica_aum_block_no_duplicate":'AMBlocks.AUM.get().defaultBlockState()' in feature
     and blockreg.count('BLOCKS.register("aum"')==1,
 "flower_requires_air_and_survival":all(s in feature for s in (
     'world.getBlockState(pos).isAir()',
     'flower.canSurvive(world,pos)',
     'world.getBlockEntity(pos)==null')),
 "baseline_grove_and_forest_unchanged":all(
     (data/"worldgen/placed_feature"/(name+".json")).is_file()
     for name in ("witchwood_grove","witchwood_forest_trees")),
 "forty_five_cp13_gametests_runnable_source":len(mainTests)==10
     and testCount==45
     and newTest.count("@GameTest(")==3
     and "@GameTestHolder(\"arsmagicalegacy\")" in newTest
     and "net.minecraft.client." not in newTest,
 "prior_v262_source_evidence_still_present":
     (root/"cp13_v262_original_worldgen_source_evidence.json").is_file(),
}
report={
 "checkpoint":"CP13 Paket 4 v3.02 SOURCE-ONLY CANDIDATE",
 "historicalReferenceJarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
 "historicalClaim":"1/35 giant Witchwood; conditional 64 Aum attempts after successful generation",
 "checks":checks,
 "cp13ForgeGameTestsDefined":testCount,
 "cp13ForgeGameTestsActuallyExecuted":0,
 "forgeCompiled":False,"worldgenFreshChunksTested":False,
 "terrrablenderWithAndWithoutTested":False,
 "survivalMultiplayerTested":False,
 "originalLostJournalProseAvailable":False,
 "releasableJarVerified":False
}
(root/"cp13_v302_paket4_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,ok in checks.items() if not ok]
if bad:raise RuntimeError("CP13 Paket4 source gate FAIL: "+", ".join(bad))
props.write_text(version.replace("mod_version=1.5.0-restored.301",
                                 "mod_version=1.5.0-restored.302",1),encoding="utf-8")
print("CP13 v3.02 SOURCE gate staged: rare successful tree has 64 original Aum attempts; 45 CP13 GameTests DEFINED, zero executed")
