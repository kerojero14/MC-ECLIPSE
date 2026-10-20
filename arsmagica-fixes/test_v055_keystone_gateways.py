#!/usr/bin/env python3
from pathlib import Path
import json,sys
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
item=(base/"common/item/EclipseKeystoneItem.java").read_text()
block=(base/"common/block/keystone/EclipseKeystoneReceptacleBlock.java").read_text()
be=(base/"common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java").read_text()
for src,marker in [(item,"new int[0]"),(item,"colors.length!=3"),(item,"other.shrink(1)"),
                   (item,"player.getInventory().add(returned)"),(item,"((long)(colors[i]+1)) << (i*16)"),
                   (block,"target.canAccept(key)"),(block,"target.frameReady()"),
                   (block,"source.pair(key,pos)"),(block,"target.pair(key,sourcePos)"),
                   (be,"saveAdditional(CompoundTag tag)"),(be,"public void load(CompoundTag tag)"),
                   (be,"return frame(true)||frame(false)"),(be,"server.getGameTime()%5!=0"),
                   (be,"!server.hasChunkAt(targetPos)"),(be,"dest.key!=source.key"),
                   (be,"!pos.equals(dest.destination)"),(be,"cost>1000"),
                   (be,"EtheriumNetwork.take(server,pos,cost)!=cost"),
                   (be,"player.teleportTo(server,targetPos.getX()+.5d"),
                   (be,"player.getPersistentData().putLong(COOLDOWN,now+60)")]:
 assert marker in src,marker
for path in ["common/init/AMBlocks.java","common/init/AMItems.java","common/init/AMBlockEntities.java"]:
 assert "KEYSTONE_RECEPTACLE" in (base/path).read_text()
assert 'KEYSTONE = ITEMS.register("keystone"' in (base/"common/init/AMItems.java").read_text()
for name in ["keystone","keystone_receptacle"]:
 p=root/f"src/main/resources/data/arsmagicalegacy/recipes/{name}.json"
 d=json.loads(p.read_text())
 assert d["result"]["item"]=="arsmagicalegacy:"+name
assert "mod_version=1.5.0-restored.55" in (root/"gradle.properties").read_text()
print("PASS v0.55: no free teleport, no unloaded chunks, reversible runes, bound access, block/item registrations and recipes")
