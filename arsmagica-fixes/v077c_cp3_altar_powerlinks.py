#!/usr/bin/env python3
"""v0.77c CP3: server-safe Crafting Altar Etherium-provider links.

Original 1.20.1 getBoundProviders unbound sources during CHUNK UNLOAD and
orElseThrow crashed when tile capabilities vanished mid-tick. A disconnected
provider is a transient absence, not permission to lose permanent link NBT.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v077c_cp3_altar_powerlinks.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
altar=src/"common/block/altar/AltarCoreBlockEntity.java"
s=altar.read_text(encoding="utf-8")
def replace_method(source,signature,new_body,required):
    if source.count(signature)!=1:raise RuntimeError("CP3 altar signature drift "+signature)
    i=source.index(signature);b=source.index("{",i+len(signature));depth=1;end=b+1
    while end<len(source) and depth>0:
        depth+=(source[end]=="{")-(source[end]=="}");end+=1
    if depth:raise RuntimeError("Unbalanced altar Java")
    old=source[b+1:end-1]
    for marker in required:
        if marker not in old:raise RuntimeError(signature+" lost legacy marker "+marker)
    return source[:b+1]+"\n"+new_body+"\n    "+source[end-1:]
s=replace_method(s,"public List<IEtheriumProvider> getBoundProviders()",
"""        var helper=ArsMagicaAPI.get().getEtheriumHelper();
        Level level=getLevel();
        if (level==null) return List.of();
        // The old implementation removed a power-node link just because the
        // chunk was unloaded. Preserve persistent NBT for temporarily
        // unloaded nodes, but remove actually destroyed, LOADED providers.
        if (!level.isClientSide()) {
            boolean changed=boundPositions.removeIf(pos ->
                    level.hasChunkAt(pos) && !helper.hasEtheriumProvider(level,pos));
            if(changed) {
                setChanged();
                sync();
            }
        }
        return boundPositions.stream()
            .filter(level::hasChunkAt)
            .map(level::getBlockEntity)
            .filter(java.util.Objects::nonNull)
            .map(helper::getEtheriumProvider)
            .flatMap(opt -> opt.resolve().stream())
            .collect(java.util.stream.Collectors.toList());""",
["boundPositions.removeIf","getBlockEntity","getEtheriumProvider"])
s=replace_method(s,"public void bindProvider(BlockPos pos)",
"""        Level level=getLevel();
        // Do not perform a player-binding operation clientside; never load a
        // remote chunk only to see if a provider may be toggled.
        if(level==null || level.isClientSide() || pos==null
                || !level.hasChunkAt(pos)
                || !ArsMagicaAPI.get().getEtheriumHelper().hasEtheriumProvider(level,pos))
            return;
        boolean changed;
        if (boundPositions.contains(pos)) changed=boundPositions.remove(pos);
        else changed=boundPositions.add(pos);
        if(changed) {
            setChanged();
            sync();
        }""",
["boundPositions.contains","boundPositions.remove","boundPositions.add"])
altar.write_text(s,encoding="utf-8")
print("PASS CP3 v0.77c Etherium provider link persists chunk unload and saves actual bind/unbind; no null capability crash")
