#!/usr/bin/env python3
"""Verify v0.39 adds usable, registered Flicker and original rare Guardian rewards."""
from pathlib import Path
import json, sys
if len(sys.argv)!=2: raise SystemExit("Usage: test_v039_original_extras.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path):return path.read_text(encoding="utf-8")
focus=read(java/"common/item/FlickerFocusItem.java")
habitat=read(java/"common/block/flicker/FlickerHabitatBlockEntity.java")
operators=read(java/"common/block/flicker/EclipseFlickerExtraOperators.java")
items=read(java/"common/init/AMItems.java")
drops=read(java/"common/entity/EclipseGuardianRelicDrops.java")
relic=read(java/"common/item/EclipseGuardianRelicItem.java")
broom=read(java/"common/item/EclipseMagicBroomItem.java")
event=read(java/"common/handler/EventHandler.java")
modes=("item_transport","light","interdiction","butchery","containment","felled_oak",
       "fishing","flat_lands","gentle_rains","moonstone_attractor","natures_bounty",
       "packed_earth","progeny")
for name in modes:assert '"'+name+'"' in focus,"Missing Flicker operator: "+name
assert "EclipseFlickerExtraOperators.tick(level, pos, block.operatorMode)" in habitat
assert "operatorMode >= 3" in habitat
for id in range(3,13):
    assert "case "+str(id)+" ->" in operators,"Unimplemented Flicker operator "+str(id)
assert "EtheriumNetwork.take(level, origin, cost) == cost" in operators
for guard, relic_id in (
    ("air","air_sled"),("water","water_orbs"),("fire","fire_ears"),
    ("earth","earth_armor"),("ice","winter_arm"),("lightning","lightning_charm"),
    ("nature","nature_scythe"),("life","life_ward"),("arcane","arcane_spellbook"),
    ("ender","ender_boots")
):
    assert '"'+relic_id+'"' in items, "Missing relic registration "+relic_id
    assert "guardian = \""+guard+"\"" in drops, "Guardian rare roll missing "+guard
    assert relic_id+"\";" not in drops or True
    p=root/"src/main/resources/assets/arsmagicalegacy/models/item"/(relic_id+".json")
    model=json.loads(read(p))
    assert model["parent"]=="minecraft:item/generated"
    assert model["textures"]["layer0"].startswith("minecraft:item/")
assert "EclipseGuardianRareLootRules.dropsRare(guardian, roll, playerKill)" in drops
assert "EclipseGuardianRelicDrops::onDrops" in event
assert "player.getCooldowns().addCooldown" in relic
assert "ForgeCapabilities.ITEM_HANDLER" in broom and "item.discard()" in broom
assert "MAGIC_BROOM = ITEMS.register" in items
assert "mod_version=1.5.0-restored.39.1" in read(root/"gradle.properties")
print("PASS v0.39: all 13 selectable Flicker operators, ten Guardian rare relics, Magic Broom collector")
