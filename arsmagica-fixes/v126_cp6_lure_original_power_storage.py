#!/usr/bin/env python3
"""CP6 v1.26 original Lure local Etherium buffer.

Verified by javap in original 1.10.2 TileEntityFlickerLure extends
TileEntityAMPower(200), getChargeRate()=5 and inherited
getRequestInterval()=20. Use saved 200-capacity buffer and 5/request
refill, with paid spawn from actual accumulated Etherium.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v126_cp6_lure_original_power_storage.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/FlickerLureBlockEntity.java"
s=p.read_text(encoding="utf-8")
def repl(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError("CP6 v126 Lure source drift: "+repr(old[:90]))
    s=s.replace(old,new,1)
repl("import net.minecraft.core.BlockPos;","import net.minecraft.core.BlockPos;\nimport net.minecraft.nbt.CompoundTag;")
repl("""    private static final int LIMIT=54;
    public FlickerLureBlockEntity""",
"""    private static final int LIMIT=54;
    private static final int CAPACITY=200;
    private static final int CHARGE_RATE=5;
    private static final int CHARGE_INTERVAL=20;
    private int storedEtherium;
    private int requestClock;
    private int captureClock;
    public int getStoredEtherium(){return storedEtherium;}

    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.putInt("cp6_lure_etherium",storedEtherium);
        tag.putInt("cp6_lure_charge_clock",requestClock);
        tag.putInt("cp6_lure_capture_clock",captureClock);
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        storedEtherium=Math.max(0,Math.min(CAPACITY,tag.getInt("cp6_lure_etherium")));
        requestClock=Math.max(0,Math.min(CHARGE_INTERVAL-1,tag.getInt("cp6_lure_charge_clock")));
        captureClock=Math.max(0,Math.min(199,tag.getInt("cp6_lure_capture_clock")));
    }

    public FlickerLureBlockEntity""")
old="""        // AM2 Spawn phase: powered lure, 5 percent random success
        // and exactly 20 Etherium on a spawn attempt.
        if(level.hasNeighborSignal(position) && level.random.nextFloat()<0.05F)
            trySpawn(level,position);
        // AM2 capture phase: every 200 ticks, irrespective of redstone.
        if(level.getGameTime()%200==0)captureNearby(level,position);"""
new="""        // In 1.10.2, TileEntityAMPower(200) requests 5 Etherium
        // every 20 ticks, regardless of whether the Lure is powered.
        if(++block.requestClock>=CHARGE_INTERVAL){
            block.requestClock=0;
            int requested=Math.min(CHARGE_RATE,CAPACITY-block.storedEtherium);
            if(requested>0){
                int drawn=EtheriumNetwork.take(level,position,requested);
                if(drawn>0 && drawn<=requested)
                    block.storedEtherium+=drawn;
            }
            block.setChanged();
        }
        // Server-only original 5 percent powered spawn attempt.
        if(level.hasNeighborSignal(position) && block.storedEtherium>=20
            && level.random.nextFloat()<0.05F)
            trySpawn(level,position,block);
        // Historical per-tile capture clock, not global world age.
        if(++block.captureClock>=200){
            block.captureClock=0;
            block.setChanged();
            captureNearby(level,position);
        }"""
repl(old,new)
repl("    private static boolean trySpawn(ServerLevel level,BlockPos position) {",
     "    private static boolean trySpawn(ServerLevel level,BlockPos position,FlickerLureBlockEntity block) {")
repl("""        // Do not create a free Flicker without paid Etherium.
        if(EtheriumNetwork.take(level,position,20)!=20)return false;
        return level.addFreshEntity(created);""",
"""        // Historical spawn price, deducted from the real stored charge.
        if(block.storedEtherium<20)return false;
        if(!level.addFreshEntity(created))return false;
        block.storedEtherium-=20;
        block.setChanged();
        return true;""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.125")!=1:raise RuntimeError("CP6 v1.26 follows v1.25")
props.write_text(v.replace("mod_version=1.5.0-restored.125",
                           "mod_version=1.5.0-restored.126"),encoding="utf-8")
print("CP6 v1.26: 200-capacity persistent Lure buffer, 5/20t refill, correct stored 20 spawn fee, local 200t capture clock")
