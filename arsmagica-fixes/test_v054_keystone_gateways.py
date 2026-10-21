#!/usr/bin/env python3
from pathlib import Path
import json,sys
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
key=(base/"common/item/EclipseKeystoneItem.java").read_text()
be=(base/"common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java").read_text()
block=(base/"common/block/keystone/EclipseKeystoneReceptacleBlock.java").read_text()
for word in ["arsmagicalegacy:keystone_runes","colors.length!=3","getDyeColor().getId()","putIntArray(KEY,colors)"]:
 assert word in key,word
for word in ["private long code;","private boolean active;","putLong(RUNES,code);","code=data.getLong(RUNES);",
             "frame(level,pos,true) || frame(level,pos,false)",
             "EtheriumNetwork.take(level,worldPosition,ACTIVATE_ETHERIUM)",
             "EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)",
             "gate.code==code","level.hasChunkAt(mutable)","level.noCollision(entity,",
             "entity.teleportTo(exit.x,exit.y,exit.z);","other.deactivate();"]:
 assert word in be,word
assert "EclipseKeystoneItem.getKey(stack)" in block
assert "KEYSTONE_RECEPTACLE" in (base/"common/init/AMBlocks.java").read_text()
assert "KEYSTONE_RECEPTACLE" in (base/"common/init/AMBlockEntities.java").read_text()
assert 'ITEMS.register("keystone_rune_key"' in (base/"common/init/AMItems.java").read_text()
for rel in ["data/arsmagicalegacy/recipes/keystone_rune_key.json","data/arsmagicalegacy/recipes/keystone_receptacle.json",
            "assets/arsmagicalegacy/models/item/keystone.json","assets/arsmagicalegacy/blockstates/keystone_receptacle.json"]:
 json.loads((root/"src/main/resources"/rel).read_text())
assert "mod_version=1.5.0-restored.54" in (root/"gradle.properties").read_text()
print("PASS v0.54 Keystone item, keying, frame validation, loaded destination gating, recipes")
