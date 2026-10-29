#!/usr/bin/env python3
"""CP12 v2.19 – original Etherium-powered Slipstream Generator.

Historical TileEntitySlipstreamGenerator: vertical 1x1 column up to
50 blocks, only where unobstructed, player LOOK UP / LOOK DOWN to move
vertically, crouch to stay still, and consumes .25 power per player per
tick. Modern Etherium providers store integer power so source debit is
accumulated fractionally (4 active ticks = 1 Etherium unit).
Port reaches adjacent existing Etherium provider BE capabilities only;
historical long-distance PowerNodeRegistry relay behavior is a separate
CP13-network integration task, never claim full network parity.
All force is server-side and line-of-sight tested; no block world grief,
no player levitation without real available Etherium.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v219_cp12_slipstream_etherium_elevator.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(rel,text):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP12 Slipstream duplicate "+rel)
 p.write_text(text,encoding="utf-8")
def swap(rel,old,after):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP12 v2.19 source anchor drift "+rel+" "+repr(old[:100]))
 p.write_text(s.replace(old,after,1),encoding="utf-8")

new("common/block/slipstream/EclipseSlipstreamGeneratorBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/** Original Slipstream Generator: wooden powered block with BE.
 * Visuals are a placeholder cube until CP14 original model/texture.
 */
public final class EclipseSlipstreamGeneratorBlock extends BaseEntityBlock {
    public EclipseSlipstreamGeneratorBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.OAK_PLANKS).strength(2f));
    }
    @Override public RenderShape getRenderShape(BlockState state){
        return RenderShape.MODEL;
    }
    @Nullable @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseSlipstreamGeneratorBlockEntity(pos,state);
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T>
            getTicker(Level level,BlockState state,BlockEntityType<T> type){
        return level.isClientSide()?null:createTickerHelper(type,
            AMBlockEntities.SLIPSTREAM_GENERATOR.get(),
            EclipseSlipstreamGeneratorBlockEntity::serverTick);
    }
}
""")
new("common/block/slipstream/EclipseSlipstreamGeneratorBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream;

import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import java.util.ArrayList;
import java.util.List;

/** A genuine resource-consuming lift, original 50-block shaft and
 * Look Up/Down flight controls with crouch to hold position.
 * Modern integer-Etherium reserve: each player costs 0.25/tick;
 * fractional cost persists across save/load to prevent free restart fuel.
 */
public final class EclipseSlipstreamGeneratorBlockEntity extends BlockEntity {
    public static final int EFFECT_HEIGHT=50;
    public static final double ETHERIUM_COST_PER_PLAYER_TICK=.25d;
    private double fuelFraction;
    public EclipseSlipstreamGeneratorBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.SLIPSTREAM_GENERATOR.get(),pos,state);
    }
    public double fractionalFuel(){return fuelFraction;}
    private static boolean clearPath(ServerLevel level,BlockPos pos,ServerPlayer player){
        Vec3 origin=new Vec3(pos.getX()+.5,pos.getY()+1.01d,pos.getZ()+.5);
        Vec3 target=player.position().add(0,.2,0);
        var hit=level.clip(new ClipContext(origin,target,
            ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,player));
        return hit.getType()==HitResult.Type.MISS;
    }
    private static boolean withinColumn(BlockPos pos,ServerPlayer player){
        if(player.isSpectator()||!player.isAlive()||player.isPassenger())return false;
        double x=player.getX(),y=player.getY(),z=player.getZ();
        return x>=pos.getX()-.2d && x<=pos.getX()+1.2d
            && z>=pos.getZ()-.2d && z<=pos.getZ()+1.2d
            && y>=pos.getY()+1d && y<=pos.getY()+EFFECT_HEIGHT+1d;
    }
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseSlipstreamGeneratorBlockEntity lift){
        if(!(level instanceof ServerLevel server)||server.getGameTime()%1!=0)return;
        AABB zone=new AABB(pos.getX()-.2,pos.getY()+1,pos.getZ()-.2,
                           pos.getX()+1.2,pos.getY()+1+EFFECT_HEIGHT,
                           pos.getZ()+1.2);
        List<ServerPlayer> passengers=server.getEntitiesOfClass(
            ServerPlayer.class,zone,p->withinColumn(pos,p)&&clearPath(server,pos,p));
        if(passengers.isEmpty())return;
        // Find a provider adjacent to the ACTUAL block; no chunk loading
        // and no imaginary power source. Integration with the historical
        // long-distance network will be a separate CP13 task.
        var helper=EtheriumHelper.instance();
        for(Direction dir:Direction.values()){
            BlockPos supply=pos.relative(dir);
            if(!server.hasChunkAt(supply))continue;
            var option=helper.getEtheriumProvider(server,supply).resolve();
            if(option.isEmpty())continue;
            var provider=option.get();
            if(provider.getAmount()<=0)continue;
            // 1 Etherium unit for four active player ticks. A full
            // player list costs exactly N*.25 units per tick.
            double next=lift.fuelFraction+
                         ETHERIUM_COST_PER_PLAYER_TICK*passengers.size();
            int debit=(int)Math.floor(next);
            if(debit>0 && provider.getAmount()<debit)continue;
            if(debit>0 && provider.consume(server,pos,debit)!=debit)continue;
            lift.fuelFraction=next-debit;
            if(debit>0)lift.setChanged();
            for(ServerPlayer player:passengers){
                Vec3 old=player.getDeltaMovement();
                double dy=old.y*.6d;
                if(Math.abs(dy)<.2d)dy=0d;
                if(!player.isShiftKeyDown()){
                    float pitch=player.getXRot();
                    if(Math.abs(pitch)>10f){
                        double factor=(pitch>0f?pitch-10f:pitch+10f)/-180d;
                        dy=Math.max(-.28d,Math.min(.28d,dy+factor));
                    }
                }
                player.setDeltaMovement(old.x,dy,old.z);
                player.fallDistance=0f;
                player.hasImpulse=true;
                player.hurtMarked=true;
            }
            if(server.getGameTime()%5==0){
                server.sendParticles(ParticleTypes.CLOUD,
                    pos.getX()+.5,pos.getY()+1.3,pos.getZ()+.5,
                    5,.30,.4,.30,.02);
            }
            return; // never charge multiple neighboring sources per tick
        }
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.putDouble("cp12SlipstreamFraction",fuelFraction);
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        double v=tag.getDouble("cp12SlipstreamFraction");
        fuelFraction=Double.isFinite(v)?Math.max(0,Math.min(.99999d,v)):0;
    }
}
""")
swap("common/init/AMBlocks.java",
'    RegistryObject<OcculusBlock>            OCCULUS',
'''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream.EclipseSlipstreamGeneratorBlock>
        SLIPSTREAM_GENERATOR = BLOCKS.register("slipstream_generator",
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream.EclipseSlipstreamGeneratorBlock::new);
    RegistryObject<OcculusBlock>            OCCULUS''')
swap("common/init/AMBlockEntities.java",
'    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE',
'''    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream.EclipseSlipstreamGeneratorBlockEntity>> SLIPSTREAM_GENERATOR =
        BLOCK_ENTITY_TYPES.register("slipstream_generator", () -> BlockEntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream.EclipseSlipstreamGeneratorBlockEntity::new,
            AMBlocks.SLIPSTREAM_GENERATOR.get()).build(null));
    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE''')
swap("common/init/AMItems.java",
'    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
'''    RegistryObject<BlockItem> SLIPSTREAM_GENERATOR =
        ITEMS.register("slipstream_generator", () -> new BlockItem(
            AMBlocks.SLIPSTREAM_GENERATOR.get(),ITEM_64));
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
assets=root/"src/main/resources/assets/arsmagicalegacy"
blockstates=assets/"blockstates/slipstream_generator.json"
model=assets/"models/block/slipstream_generator.json"
item=assets/"models/item/slipstream_generator.json"
for file,data in (
 (blockstates,{"variants":{"":{"model":"arsmagicalegacy:block/slipstream_generator"}}}),
 (model,{"parent":"minecraft:block/cube_all",
    "textures":{"all":"minecraft:block/stripped_oak_log"}}),
 (item,{"parent":"arsmagicalegacy:block/slipstream_generator"})):
 file.parent.mkdir(parents=True,exist_ok=True)
 if file.exists():raise RuntimeError("CP12 Slipstream asset collision "+str(file))
 file.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/slipstream_generator.json"
loot.parent.mkdir(parents=True,exist_ok=True)
if loot.exists():raise RuntimeError("CP12 Slipstream loot collision")
loot.write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
 "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:slipstream_generator"}],
 "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n",encoding="utf-8")
for lang,label in (("en_us","Slipstream Generator"),("de_de","Luftstromgenerator")):
 p=assets/"lang"/(lang+".json")
 d=json.loads(p.read_text(encoding="utf-8"))
 d["block.arsmagicalegacy.slipstream_generator"]=label
 d["item.arsmagicalegacy.slipstream_generator"]=label
 p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.218")!=1:raise RuntimeError("CP12 v2.19 follows v2.18")
props.write_text(s.replace("mod_version=1.5.0-restored.218","mod_version=1.5.0-restored.219"),encoding="utf-8")
print("CP12 v2.19 true powered 50-block Slipstream lift, real Etherium consumption, NBT, look-driven levitation; adjacent provider limitation; not compiled")
