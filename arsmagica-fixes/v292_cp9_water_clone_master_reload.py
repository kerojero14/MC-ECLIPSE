#!/usr/bin/env python3
"""Paket 2 CP9 v2.92: persist/relink Water Guardian clone ownership across
save/reload. Existing v1.75 clone->uber-spin phase is retained. Never
force-load a chunk or promote a clone to a new boss. Source only.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v292_cp9_water_clone_master_reload.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/WaterGuardian.java"
code=p.read_text(encoding="utf-8")
def replace(before,after):
 global code
 if code.count(before)!=1:
  raise RuntimeError("CP9 v2.92 WaterGuardian source drift: "+repr(before[:100])+": "+str(code.count(before)))
 code=code.replace(before,after,1)
replace("import net.minecraft.nbt.CompoundTag;",
        "import net.minecraft.nbt.CompoundTag;\nimport java.util.UUID;")
replace("""    private WaterGuardian clone2 = null;
    private boolean uberSpinReady;""",
"""    private WaterGuardian clone2 = null;
    private UUID cp9SavedCloneMaster;
    private int cp9CloneMasterRestoreTicks;
    private boolean uberSpinReady;""")
replace('        pCompound.putBoolean("CP9UberSpinReady",uberSpinReady);',
'''        pCompound.putBoolean("CP9UberSpinReady",uberSpinReady);
        // Clone's original master is a runtime reference: save the UUID
        // so a real server restart does not silently remove the whole
        // clone/uber-spin attack phase on the next tick.
        if(isClone()){
            UUID id=master!=null?master.getUUID():cp9SavedCloneMaster;
            if(id!=null)pCompound.putUUID("CP9CloneMaster",id);
        }''')
replace('        uberSpinReady=pCompound.getBoolean("CP9UberSpinReady");',
'''        uberSpinReady=pCompound.getBoolean("CP9UberSpinReady");
        cp9SavedCloneMaster=pCompound.hasUUID("CP9CloneMaster")
            ?pCompound.getUUID("CP9CloneMaster"):null;
        cp9CloneMasterRestoreTicks=0;
        // Entity references do not survive a new JVM/world load.
        master=null;
        clone1=null;
        clone2=null;''')
replace("""        if (!level().isClientSide() && isClone() && (master == null || tickCount > 400)) {
            remove(RemovalReason.KILLED);
        }""",
"""        if(!level().isClientSide() && isClone()){
            if(master==null && cp9SavedCloneMaster!=null
                && level() instanceof net.minecraft.server.level.ServerLevel server){
                // Only inspect already-loaded entities. Do not load chunks
                // or permit a client-supplied UUID to create/replace bosses.
                var candidate=server.getEntity(cp9SavedCloneMaster);
                if(candidate instanceof WaterGuardian restored
                    && restored!=this && !restored.isClone()
                    && restored.isAlive() && !restored.isRemoved()){
                    master=restored;
                    restored.cp9AttachRestoredClone(this);
                    cp9SavedCloneMaster=null;
                }
            }
            if(tickCount>400 || master!=null
                    &&(!master.isAlive() || master.isRemoved())
                    || master==null && (++cp9CloneMasterRestoreTicks>100
                        ||cp9SavedCloneMaster==null)){
                remove(RemovalReason.KILLED);
            }
        }""")
replace("""    public void setClones(WaterGuardian clone1, WaterGuardian clone2) {
        this.clone1 = clone1;
        this.clone2 = clone2;
    }""",
"""    public void setClones(WaterGuardian clone1, WaterGuardian clone2) {
        this.clone1 = clone1;
        this.clone2 = clone2;
    }

    /** Restore the two-clone ownership limit without spawning new mobs.
     * A boss must not acquire a third phantom clone via malformed NBT.
     */
    private void cp9AttachRestoredClone(WaterGuardian clone){
        if(isClone() || clone==this || clone1==clone || clone2==clone)return;
        if(clone1==null || clone1.isRemoved() || !clone1.isAlive())clone1=clone;
        else if(clone2==null || clone2.isRemoved() || !clone2.isAlive())clone2=clone;
        else clone.kill();
    }""")
replace("""        entityData.set(IS_CLONE, true);
        this.master = master;""",
"""        entityData.set(IS_CLONE, true);
        this.master = master;
        cp9SavedCloneMaster=master==null?null:master.getUUID();
        cp9CloneMasterRestoreTicks=0;""")
p.write_text(code,encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.291")!=1:
 raise RuntimeError("CP9 v2.92 follows CP3 v2.91")
props.write_text(v.replace("mod_version=1.5.0-restored.291",
                           "mod_version=1.5.0-restored.292",1),encoding="utf-8")
print("CP9 v2.92 Water Guardian clones save master UUID and relink after server reload, capped without chunk loads; no Forge tests run")
