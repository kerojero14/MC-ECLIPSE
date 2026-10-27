#!/usr/bin/env python3
"""CP4 v0.93: exact original Conduit roles and six-direction placement.

Verified against the user's original ArsMagica2-1.10.2-1.5.1-19.jar
am2.blocks.tileentity.TileEntityEssenceConduit:
  getChargeRate()=1
  canRequestPower()=!redstonePowered
  canProvidePower(PowerTypes)=false
  canRelayPower(PowerTypes)=true UNCONDITIONALLY.
Old CP4 v0.82–v0.92 incorrectly disabled relaying on Redstone.
Fix provider routing and old test expectations, keeping original visuals.
The 1.10.2 BlockEssenceConduit stores all six EnumFacing directions.
"""
import json
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v093_cp4_original_conduit_semantics.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(rel,old,new):
    path=base/rel
    s=path.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP4 v0.93 code drift: "+rel+" "+str(s.count(old))+" "+old[:100])
    path.write_text(s.replace(old,new,1),encoding="utf-8")
be="common/block/power/EclipseEssenceConduitBlockEntity.java"
edit(be,
"""    public boolean mayRelay(){
        return level!=null && !level.hasNeighborSignal(worldPosition);
    }""",
"""    /** Historical TileEntityEssenceConduit.canRelayPower() returns true:
     * Redstone blocks the conduit power REQUEST, not its relay function.
     * The pathfinder performs loaded-chunk validity checks separately.
     */
    public boolean mayRelay(){
        return level!=null && !isRemoved();
    }
    /** Historical canRequestPower() = !redstonePowered. */
    public boolean mayRequest(){
        return level!=null && !level.hasNeighborSignal(worldPosition);
    }
    /** Original chargeRate=1; this relay never supplies or generates power. */
    public int getChargeRate(){return 1;}
    public boolean mayProvide(){return false;}""")
graph="common/block/power/EclipsePowerNodePathfinder.java"
edit(graph,
"""                           || level.hasNeighborSignal(possible)
                           || !(level.getBlockEntity(possible) instanceof EclipseEssenceConduitBlockEntity relay)""",
"""                           || !(level.getBlockEntity(possible) instanceof EclipseEssenceConduitBlockEntity relay)""")
block="common/block/power/EclipseEssenceConduitBlock.java"
edit(block,
"""import net.minecraft.core.BlockPos;""",
"""import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;""")
edit(block,
"""        registerDefaultState(stateDefinition.any().setValue(BlockStateProperties.POWERED,false));""",
"""        registerDefaultState(stateDefinition.any()
            .setValue(BlockStateProperties.POWERED,false)
            .setValue(BlockStateProperties.FACING,Direction.UP));""")
edit(block,
"""        builder.add(BlockStateProperties.POWERED);""",
"""        builder.add(BlockStateProperties.POWERED,BlockStateProperties.FACING);""")
edit(block,
"""        return defaultBlockState().setValue(BlockStateProperties.POWERED,
            context.getLevel().hasNeighborSignal(context.getClickedPos()));""",
"""        return defaultBlockState()
            .setValue(BlockStateProperties.FACING,context.getClickedFace().getOpposite())
            .setValue(BlockStateProperties.POWERED,
                context.getLevel().hasNeighborSignal(context.getClickedPos()));""")
edit(block,
"""    @Override
    public void neighborChanged(BlockState state,Level level,BlockPos pos,""",
"""    @Override public BlockState rotate(BlockState state,Rotation rotation){
        return state.setValue(BlockStateProperties.FACING,
                 rotation.rotate(state.getValue(BlockStateProperties.FACING)));
    }
    @Override public BlockState mirror(BlockState state,Mirror mirror){
        return state.rotate(mirror.getRotation(state.getValue(BlockStateProperties.FACING)));
    }
    @Override
    public void neighborChanged(BlockState state,Level level,BlockPos pos,""")
edit(block,
"""                relay.mayRelay() ? "ON":"OFF",EclipsePowerNodePathfinder.RADIUS""",
"""                relay.mayRelay() ? "ON":"OFF",relay.mayRequest() ? "ON":"OFF",
                EclipsePowerNodePathfinder.RADIUS""")
assets=root/"src/main/resources/assets/arsmagicalegacy"
states=assets/"blockstates/essence_conduit.json"
before=json.loads(states.read_text(encoding="utf-8"))
if set(before["variants"])!={"powered=false","powered=true"}:
    raise RuntimeError("Conduit v0.91 redstone state model changed")
directions={
 "up":(0,0), "down":(180,0), "north":(90,0), "south":(270,0),
 "west":(90,270), "east":(90,90)
}
variants={}
for direction,(x,y) in directions.items():
    for powered in ("false","true"):
        variants[f"facing={direction},powered={powered}"]={
            "model":"arsmagicalegacy:block/essence_conduit_disabled" if powered=="true"
                    else "arsmagicalegacy:block/essence_conduit_enabled",
            "x":x,"y":y
        }
states.write_text(json.dumps({"variants":variants},indent=2)+"\n",encoding="utf-8")

# Fix two older runtime tests built before the original JAR bytecode audit:
# They must assert relay remains enabled even when Redstone is powered.
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
relay=tests/"EclipseCP4RelayGameTests.java"
source=relay.read_text(encoding="utf-8")
old="""        if(relay.mayRelay()){
            h.fail("Conduit incorrectly relays while powered by Redstone");return;
        }"""
new="""        if(!relay.mayRelay() || relay.mayRequest()){
            h.fail("Original Conduit must relay, but not request, under Redstone");return;
        }"""
if source.count(old)!=1:raise RuntimeError("Older relay test changed, cannot correct historical semantics")
source=source.replace(old,new,1).replace(
    """        if(!relay.mayRelay()){
            h.fail("Conduit did not reenable when Redstone was removed");return;
        }""",
    """        if(!relay.mayRelay() || !relay.mayRequest()){
            h.fail("Unpowered Conduit must relay AND be permitted to request");return;
        }""",1)
relay.write_text(source,encoding="utf-8")
visual=tests/"EclipseCP4ConduitVisualGameTests.java"
source=visual.read_text(encoding="utf-8")
old="""           ||node.mayRelay()){
            h.fail("Conduit visual state did not switch off with Redstone");return;"""
new="""           ||!node.mayRelay() ||node.mayRequest()){
            h.fail("Conduit state or original request/relay logic wrong under Redstone");return;"""
if source.count(old)!=1:raise RuntimeError("Earlier visual test no longer has old relay claim")
source=source.replace(old,new,1)
source=source.replace(
"""           ||!node.mayRelay()){
            h.fail("Conduit visual state did not resume when Redstone was removed");return;""",
"""           ||!node.mayRelay() ||!node.mayRequest()){
            h.fail("Conduit visual state/request logic failed after Redstone removal");return;""",1)
visual.write_text(source,encoding="utf-8")

langs=assets/"lang"
for locale,message in (
 ("en_us","Essence Conduit: relay %s | requesting %s | range %s blocks"),
 ("de_de","Essence Conduit: Relais %s | Energieanforderung %s | Funkweite %s Blöcke")
):
    path=langs/(locale+".json")
    d=json.loads(path.read_text(encoding="utf-8"))
    key="message.arsmagicalegacy.essence_conduit_status"
    if key not in d:raise RuntimeError("Missing original Conduit tooltip "+locale)
    d[key]=message
    path.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.92")!=1:raise RuntimeError("v0.93 requires v0.92")
props.write_text(s.replace("mod_version=1.5.0-restored.92",
                           "mod_version=1.5.0-restored.93"),encoding="utf-8")
print("PASS CP4 v0.93 exact 1.10.2 Conduit canRelay/canRequest, six-direction placement, corrected older runtime tests")
