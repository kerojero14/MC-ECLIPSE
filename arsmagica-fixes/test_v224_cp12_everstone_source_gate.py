#!/usr/bin/env python3
"""CP12 v2.24 source-only Everstone gate. Not a substitute for Forge."""
from pathlib import Path
import sys,json,re
if len(sys.argv)!=2:raise SystemExit("Usage: test_v224_cp12_everstone_source_gate.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12EverstoneGameTests.java"
def src(path):return (java/path).read_text(encoding="utf-8")
b=src("common/block/everstone/EclipseEverstoneBlock.java")
be=src("common/block/everstone/EclipseEverstoneBlockEntity.java")
checks={
 "exactly_one_block_registration":src("common/init/AMBlocks.java").count('BLOCKS.register("everstone"')==1,
 "exactly_one_block_item":src("common/init/AMItems.java").count('ITEMS.register("everstone"')==1,
 "exactly_one_blockentity_registration":src("common/init/AMBlockEntities.java").count('BLOCK_ENTITY_TYPES.register("everstone"')==1,
 "state_phasing":all(x in b for x in ('BooleanProperty SOLID','BooleanProperty HAS_FACADE',
                                      'state.getValue(SOLID)?Shapes.block():Shapes.empty()')),
 "server_only_26_neighbors_bounded":all(x in be for x in (
     'MAX_NETWORK_NODES=2048','for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)',
     'server.hasChunkAt(next)','getBestNeighborSignal(current)','ArrayDeque<BlockPos>')),
 "powered_state_from_live_roots":all(x in be for x in (
     'anyPower&&!overflow','poweredFromEverstone=linked','poweredFromRedstone=directlyPowered')),
 "timer_saved_and_rebuild":all(x in be for x in (
     'RECONSTRUCT_TICKS=100','reconstructTimer--','if(be.reconstructTimer==0)be.sync()',
     'tag.putInt("reconstructTimer",reconstructTimer)')),
 "facade_persistent_reload":all(x in be for x in (
     'NbtUtils.writeBlockState(facade)','pendingFacade','void onLoad()','restoreFacade()')),
 "source_wrench_and_blocksample":all(x in b for x in (
     'AMItems.CRYSTAL_WRENCH','item.getBlock().defaultBlockState()','be.setFacade(candidate)')),
 "assets":all((assets/p).exists() for p in (
     "blockstates/everstone.json","models/block/everstone.json","models/item/everstone.json")),
 "original_everstone_png":(assets/"textures/block/everstone.png").read_bytes()[:8]==bytes((137,80,78,71,13,10,26,10)),
 "loot":(root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/everstone.json").exists(),
 "five_forge_gametests_defined":test.read_text(encoding="utf-8").count("@GameTest(")==5,
 "version_224":"mod_version=1.5.0-restored.224" in (root/"gradle.properties").read_text(encoding="utf-8")
}
report={
 "checkpoint":"CP12 PARTIAL v2.24",
 "status":"SOURCE GATE ONLY; no Forge compile, no GameTest execution, no gameplay/Survival verification",
 "known_CP12_forge_gametests_defined":16,
 "known_CP12_forge_gametests_executed":0,
 "everstone_facade_rendering":"placeholder; dynamic sampled-block facade model not yet implemented",
 "everstone_reconstruction_ticks":"100 modern default, original AMConfig value not verified",
 "outstanding":["nine Crystal Marker modes and Flicker links",
                "full network Slipstream provider power graph",
                "dimension transfer and real 2-player survival riding/chest deposit",
                "Forge compilation and actual GameTests", "original visual/SFX fidelity"],
 "checks":checks
}
(root/"cp12_v224_source_evidence.json").write_text(
    json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[n for n,valid in checks.items() if not valid]
if bad:raise SystemExit("CP12 Everstone source gate failed: "+", ".join(bad))
print("CP12 v2.24 static source gate passed; Everstone tests defined (5), not executed")
