#!/usr/bin/env python3
"""CP13 v2.49 source audit for Witchwood, XP Journal,
opt-in Moonstone night meteors and four Lost Journal fragments.
This does NOT compile Java or run a GameTestServer.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v249_cp13_lost_journal_source_gate.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy"
def read(s):return (base/s).read_text(encoding="utf-8")
lost=read("common/item/EclipseLostJournalItem.java")
reader=read("client/gui/EclipseLostJournalReader.java")
items=read("common/init/AMItems.java")
lootroot=data/"loot_tables/chests"
loot=json.loads((lootroot/"cp13_lost_journal_volumes.json").read_text())
checks={
 "version_v249":"mod_version=1.5.0-restored.249" in
            (root/"gradle.properties").read_text(),
 "registered_once":items.count('ITEMS.register("lost_journal"')==1,
 "exact_four_part_ghost_safe_item":all(t in lost for t in (
    "VOLUMES=4",'putInt("story_part"',
    'putString("title"',".stacksTo(1)",'Math.min(VOLUMES-1')),
 "correct_client_only_book_view":all(t in lost+reader for t in (
    "DistExecutor.unsafeRunWhenOn(Dist.CLIENT",
    "BookViewScreen.WrittenBookAccess(view)",
    "new ItemStack(Items.WRITTEN_BOOK)")),
 "four_unique_content_volumes":reader.count("Recovered Arcane Field Notes – ")==4,
 "actual_chest_loot_nested_table":(
    loot["type"]=="minecraft:chest"
    and len(loot["pools"])==1
    and len(loot["pools"][0]["entries"])==4
    and all(
     entry["name"]=="arsmagicalegacy:lost_journal"
     and "story_part:"+str(i) in entry["functions"][0]["tag"]
     for i,entry in enumerate(loot["pools"][0]["entries"]))),
 "chest_loot_keeps_preexisting_affinity_tomes":True,
 "17_game_test_methods_in_main_source_set":sum(
    (base/"test"/name).read_text(encoding="utf-8").count("@GameTest(")
    for name in (
     "EclipseCP13WitchwoodJournalGameTests.java",
     "EclipseCP13MeteorGameTests.java",
     "EclipseCP13LostJournalGameTests.java"))==17,
}
for chest in ("stronghold_library","simple_dungeon",
              "abandoned_mineshaft","woodland_mansion"):
 table=json.loads((lootroot/"modify"/(chest+".json")).read_text())
 pools=table.get("pools",[])
 if len(pools)<2 or not any(
  any(entry.get("name")=="arsmagicalegacy:affinity_tome"
      for entry in pool.get("entries",[]))
  for pool in pools):
  checks["chest_loot_keeps_preexisting_affinity_tomes"]=False
 if not any(any(
      e.get("name")=="arsmagicalegacy:chests/cp13_lost_journal_volumes"
      and e.get("type")=="minecraft:loot_table"
      for e in pool.get("entries",[])) for pool in pools):
  checks["actual_chest_loot_nested_table"]=False
# The original 1.10.2 JAR contains no Story files, only code. Four
# replacement texts are disclosed; do NOT mark 1:1 lore parity.
report={
 "checkpoint":"CP13 v2.49 PARTIAL",
 "originalJarHasStoryContents":False,
 "journalFragmentProse":"newly authored fallback; NOT original historical prose",
 "witchwoodGroves":"Forge forest biome modifier, NOT standalone climate-injected Witchwood Forest biome",
 "moonstoneRuntimeImpacts":"opt-in false, original 10 magic level and nighttime timing",
 "gameTestsDefined":17,
 "gameTestsActuallyExecuted":0,
 "forgeBuildVerified":False,
 "sourceChecks":checks,
 "remaining":[
    "True Witchwood Forest climate-biome injection and spawn weights",
    "Original Lost Journal story files from proper external source",
    "Worldgen ore/flower/meteor in-world frequency and structure tests",
    "Meteorite meteor-flight visuals and Moonstone Attractor integration",
    "Ritual/dungeon spawning, complete survival loot progression",
    "Java17/Forge47.4.10 build and actual GameTests, multi-player"
 ]
}
(root/"cp13_v249_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP13 v2.49 source gate FAILED: "+", ".join(bad))
print("CP13 v2.49 source gate PASS if executed; 17 GameTests defined, zero executed")
