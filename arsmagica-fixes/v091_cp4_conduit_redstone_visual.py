#!/usr/bin/env python3
"""CP4 v0.91: actual powered/unpowered Essence Conduit in-world state.

Original AM2 JAR: TileEntityEssenceConduit.canRelayPower=true, and on a
redstone signal the relay is disabled. The original 64x32 "essenceConduit"
and "essenceConduitUnpowered" atlas textures contain matching 16x16 regions
at (32,16)-(48,32), copied losslessly into two Forge block model textures.
The historical animated TESR remains separate polish; these are real
redstone-responsive rendered BlockStates, not inert texture files.

Requires v0.90 and does NOT introduce another item or duplicate registry.
"""
from pathlib import Path
import base64,hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v091_cp4_conduit_redstone_visual.py arsmagica-upstream")
root=Path(sys.argv[1])
block=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power/EclipseEssenceConduitBlock.java"
s=block.read_text(encoding="utf-8")
def replace(a,b):
    global s
    if s.count(a)!=1:raise RuntimeError("Conduit original source drift "+a[:95]+" count="+str(s.count(a)))
    s=s.replace(a,b,1)
replace("import net.minecraft.world.level.block.Blocks;",
"""import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.item.context.BlockPlaceContext;
import org.jetbrains.annotations.Nullable;""")
replace("""    public EclipseEssenceConduitBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.AMETHYST_BLOCK).strength(2f,4f).noOcclusion());
    }""",
"""    public EclipseEssenceConduitBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.AMETHYST_BLOCK).strength(2f,4f).noOcclusion());
        registerDefaultState(stateDefinition.any().setValue(BlockStateProperties.POWERED,false));
    }
    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder){
        builder.add(BlockStateProperties.POWERED);
    }
    @Nullable @Override
    public BlockState getStateForPlacement(BlockPlaceContext context){
        return defaultBlockState().setValue(BlockStateProperties.POWERED,
            context.getLevel().hasNeighborSignal(context.getClickedPos()));
    }
    @Override
    public void neighborChanged(BlockState state,Level level,BlockPos pos,
                                Block neighbor,BlockPos neighborPos,boolean moving){
        super.neighborChanged(state,level,pos,neighbor,neighborPos,moving);
        if(!level.isClientSide())syncPowered(state,level,pos);
    }
    @Override
    public void onPlace(BlockState state,Level level,BlockPos pos,
                        BlockState replaced,boolean moving){
        super.onPlace(state,level,pos,replaced,moving);
        if(!level.isClientSide())syncPowered(state,level,pos);
    }
    private static void syncPowered(BlockState state,Level level,BlockPos pos){
        boolean powered=level.hasNeighborSignal(pos);
        if(state.getValue(BlockStateProperties.POWERED)!=powered)
            level.setBlock(pos,state.setValue(BlockStateProperties.POWERED,powered),Block.UPDATE_CLIENTS);
    }""")
block.write_text(s,encoding="utf-8")
assets=root/"src/main/resources/assets/arsmagicalegacy"
textures={
 "essence_conduit_enabled":(
  "644bae33cb0485c8b3f543c2977ddc7b6d419fa4c92c0362d393624df4c960d9",
  "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACBElEQVR42lWSzW6jMBSFP9vXxjRto6RSpK77Nn2Avr+UTUU3JCkBjH9mkbE1g8QCA+d+59yjvr6+yuVyQUTQWmOt5ff3l/1+j/eeGCO3241hGHh7e0NrzbIsOOfY7/dIjBEA7z0AXdeRc6aUwuVyYV1Xuq7j4+MDpRQiwjAMWGuJMSKfn5/knFFKcTqdOJ/PaK3RWhNCQGvdBEsppJTw3jNNEzlndMU2xjAMA845uq57qIu0n3e7HX3f03UdzjmUUmitEWNMOwSY55l5nnl5eWGaJkIIWGs5Ho9Yazmfz/z8/PD8/EwpBUkpsSwLxhistZRSCCEgIry/vyMibNtGzpnr9YqIcDgc0FoDIKUUlmVh27aWulKq+VVKsW0b0zRRA6+DAGS32zFNE6UUcs6ICE9PT6zryjiOAOSc27sqaIx5WKjodZoxBhFpz845SimNwDmHtbZR6opcbxHBWsvhcCClxDRNrOuKUgqAEAL3+52U0kOg4tVt9H1P3/eklACacO2B1hrvPSmlhy3vPdu2tYDmeSal1Br5r5V6pZTo+/7RlZqmMaatpgYaY2wkf1vXrNzvd6y1yPf3N6WU1qz6wel0wjnX6qy1bkOqbe/9g8Bai4j8t7JxHAkhNKIYY6PIOfP6+kpKCRnHEWttW1elOR6P9H2PMYaUEiGEloUxhuv1SoyRPy/MYkqjcM6bAAAAAElFTkSuQmCC"),
 "essence_conduit_disabled":(
  "ca24958e3b7ff1bfe5e511d53d6095d336bc44b2217105a005772649936da57b",
  "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAACTklEQVR42j3Sz2pkRQCF8V9V1/2T20l3SGJUhEEJyMAguPc95n3FNxAEURcSnBFbDel0p3P73uoqFzN4NmdxVt/HCW/fvq3b7VZKSYxR0zT2+731eq3vezlnu93OZrNxfX0txmgcR23bWq/XUs4Z9H0Puq5TSlFrtd1uHY9HXde5u7sTQpBSstlsNE0j5yz87KZOZtHszfWNH/69F9G79miSBNkso5iNslv8nsgIv/mkxv/HSTHr8V6SMJoV3PTJtCgOsn557v7pSUYcBDeJu7PGm7PGp12nmH3VnIMHWcHXq5Vvbr8QT9GPz0+uY3AbSAeTnGdnoZWGpfry4h+NV3Pru4svGc7YP8q70d/7vcux9a1GK4BUVBsLT/PC7TY7SJKVomGsxMb8PLvHQcVgheJDwuiu3suy6lKv1RpVDx4ks4gJk2oQJLNHyfARLXVhZVVnB0XU6S30GL2IOG9btVbv5tledeVkHbK66NU6ic/1JCIJotngYNlwd3FjlLyfiu1M0ogaD3rvavzwgVMnFWST3uzGQvj8kpR4vxANEqIgO8qSQTRYGk2SRrroHqXj0ahRnPFnZ1Qsz47Gl8loFgVXguLERx+f6RycJOWoLk5CTBYKjtp5NpkcHIwqgkmrR9Qqqj+MLgXp+/mvDzZPjWgnGZC8vggupqqcslar5WMHGVlwlUinIUirQScJh4V4mMizXxYn0+JZPC0UjYMqm7QY8WoIdl2Qfuqq8/nZeWnFMSs5inqvLnqDlfPnIu2Tx5JFjVVMlsvq1+nRTvAf9/MbIhTL8mEAAAAASUVORK5CYII=")
}
for name,(expected,encoded) in textures.items():
    png=base64.b64decode(encoded)
    if hashlib.sha256(png).hexdigest()!=expected:
        raise RuntimeError("User's original 1.10.2 Conduit atlas pixel data changed "+name)
    file=assets/"textures/block"/(name+".png")
    if file.exists():raise RuntimeError("Existing texture conflict "+name)
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_bytes(png)
for name in textures:
    file=assets/"models/block"/(name+".json")
    if file.exists():raise RuntimeError("Block model already exists "+name)
    file.write_text(json.dumps({"parent":"minecraft:block/cube_all",
                               "textures":{"all":"arsmagicalegacy:block/"+name}},indent=2)+"\n")
state=assets/"blockstates/essence_conduit.json"
data=json.loads(state.read_text(encoding="utf-8"))
if data!={"variants":{"":{"model":"arsmagicalegacy:block/essence_conduit"}}}:
    raise RuntimeError("Conduit blockstate drift; would overwrite hand-authored variants")
state.write_text(json.dumps({"variants":{
    "powered=false":{"model":"arsmagicalegacy:block/essence_conduit_enabled"},
    "powered=true":{"model":"arsmagicalegacy:block/essence_conduit_disabled"}
}},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.90")!=1:raise RuntimeError("v0.91 needs v0.90")
props.write_text(s.replace("mod_version=1.5.0-restored.90",
                           "mod_version=1.5.0-restored.91"),encoding="utf-8")
print("PASS CP4 v0.91: original powered/unpowered Conduit atlas art, real redstone-synced rendered BlockState")
