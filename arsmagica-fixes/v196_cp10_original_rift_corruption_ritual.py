#!/usr/bin/env python3
"""CP10 v1.96 – historically shaped Rift corruption ritual -> real Inert Spawner.

Original Mithion RitualShapeHelper.initCorruption() has two alternate
orientation groups (North-South / West-East), each 16 Wizard's Chalk
and 4 candles around a real vanilla Mob Spawner block.
Rift spell uses an exact two-item reagent check in radius 3:
  1 Monster Focus, 1 Ender Affinity Essence.
The vanilla modern 1.20.1 candle replaces the unregistered old AM candle.
All blocks and reagents are checked before consuming anything; unrelated
mob spawners never get destroyed by a normal Rift spell. The resulting
Inert Spawner is a real placeable block, not a renamed paper item.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v196_cp10_original_rift_corruption_ritual.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(path,before,after):
    p=src/path;s=p.read_text(encoding="utf-8")
    if s.count(before)!=1:raise RuntimeError("CP10 v1.96 drift "+str(p)+" "+repr(before[:100]))
    p.write_text(s.replace(before,after,1),encoding="utf-8")
def new(path,code):
    p=src/path;p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():raise RuntimeError("CP10 duplicate "+path)
    p.write_text(code,encoding="utf-8")

new("common/ritual/EclipseRiftCorruptionRitual.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.ritual;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAffinities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import java.util.ArrayList;
import java.util.List;

/** Public original RitualShapeHelper.initCorruption(), both rotations.
 * Only a successful ritual consumes the existing spawner and reagents.
 * Vanilla candles stand in for removed AM candles. Both must be
 * physically present; no free conversion from a Rift block hit.
 */
public final class EclipseRiftCorruptionRitual {
    private EclipseRiftCorruptionRitual(){}
    private static final int[][] NS_CHALK={
        {0,1},{0,-1},
        {1,2},{1,-2},{-1,2},{-1,-2},
        {2,2},{2,0},{2,-2},{-2,2},{-2,0},{-2,-2},
        {3,1},{3,-1},{-3,1},{-3,-1}
    };
    private static final int[][] NS_CANDLE={
        {2,1},{2,-1},{-2,1},{-2,-1}
    };
    private static final int[][] WE_CHALK={
        {1,0},{-1,0},
        {2,1},{-2,1},{2,-1},{-2,-1},
        {2,2},{0,2},{-2,2},{2,-2},{0,-2},{-2,-2},
        {1,3},{-1,3},{1,-3},{-1,-3}
    };
    private static final int[][] WE_CANDLE={
        {1,2},{-1,2},{1,-2},{-1,-2}
    };
    public static int chalkCount(){return NS_CHALK.length;}
    public static int candleCount(){return NS_CANDLE.length;}
    private static boolean matches(ServerLevel level,BlockPos center,
                                    int[][] chalk,int[][] candles){
        for(int[] pos:chalk){
            BlockPos p=center.offset(pos[0],0,pos[1]);
            if(!level.hasChunkAt(p)
                ||!level.getBlockState(p).is(AMBlocks.WIZARDS_CHALK.get()))
                return false;
        }
        for(int[] pos:candles){
            BlockPos p=center.offset(pos[0],0,pos[1]);
            if(!level.hasChunkAt(p)
                ||!level.getBlockState(p).is(BlockTags.CANDLES))
                return false;
        }
        return true;
    }
    public static boolean isValidStructure(ServerLevel level,BlockPos center){
        return matches(level,center,NS_CHALK,NS_CANDLE)
            ||matches(level,center,WE_CHALK,WE_CANDLE);
    }
    private static boolean isEnderEssence(ItemStack stack){
        return stack.is(AMItems.AFFINITY_ESSENCE.get())
            && ArsMagicaAPI.get().getAffinityHelper()
                .getAffinityForStack(stack)==AMAffinities.ENDER.get();
    }
    /** Called ONLY after block spell ingredient checks succeed and only
     * by the server. False means no conversion and no resource loss.
     */
    public static boolean convert(ServerLevel level,BlockPos center){
        if(!level.hasChunkAt(center)
            ||!level.getBlockState(center).is(Blocks.SPAWNER)
            ||!level.getWorldBorder().isWithinBounds(center))
            return false;
        boolean ns=matches(level,center,NS_CHALK,NS_CANDLE);
        boolean we=!ns && matches(level,center,WE_CHALK,WE_CANDLE);
        if(!ns && !we)return false;
        // Historical reagent scan is same Y, within 3 horizontal blocks
        // and requires exactly one dropped Monster Focus + Ender Essence.
        AABB search=new AABB(center.getX()-3,center.getY(),center.getZ()-3,
                             center.getX()+4,center.getY()+1,center.getZ()+4);
        List<ItemEntity> drops=level.getEntitiesOfClass(ItemEntity.class,
            search,e->e.isAlive() && !e.getItem().isEmpty());
        if(drops.size()!=2)return false;
        ItemEntity focus=null,essence=null;
        for(ItemEntity drop:drops){
            ItemStack stack=drop.getItem();
            if(stack.getCount()!=1)return false;
            if(stack.is(AMItems.MONSTER_FOCUS.get()))focus=drop;
            else if(isEnderEssence(stack))essence=drop;
            else return false;
        }
        if(focus==null||essence==null)return false;
        // Remove the spawner first; if the world refuses to change,
        // do not consume anything. We never drop a spawner block item.
        if(!level.setBlock(center,Blocks.AIR.defaultBlockState(),3))
            return false;
        int[][] chalk=ns?NS_CHALK:WE_CHALK;
        int[][] candles=ns?NS_CANDLE:WE_CANDLE;
        for(int[] offset:chalk)
            level.removeBlock(center.offset(offset[0],0,offset[1]),false);
        for(int[] offset:candles)
            level.removeBlock(center.offset(offset[0],0,offset[1]),false);
        focus.discard();
        essence.discard();
        ItemEntity inert=new ItemEntity(level,center.getX()+.5,
          center.getY()+.5,center.getZ()+.5,
          new ItemStack(AMItems.INERT_SPAWNER.get()));
        level.addFreshEntity(inert);
        return true;
    }
}
""")

replace("common/init/AMBlocks.java",
'    RegistryObject<WizardsChalkBlock>       WIZARDS_CHALK               = BLOCKS.register("wizards_chalk",               WizardsChalkBlock::new);',
'''    RegistryObject<WizardsChalkBlock>       WIZARDS_CHALK               = BLOCKS.register("wizards_chalk",               WizardsChalkBlock::new);
    RegistryObject<Block> INERT_SPAWNER = BLOCKS.register("inert_spawner", () -> new Block(BlockBehaviour.Properties.copy(Blocks.SPAWNER).noLootTable()));''')
replace("common/init/AMItems.java",
'    RegistryObject<WizardsChalkItem>             WIZARDS_CHALK                    = ITEMS.register("wizards_chalk", WizardsChalkItem::new);',
'''    RegistryObject<WizardsChalkItem>             WIZARDS_CHALK                    = ITEMS.register("wizards_chalk", WizardsChalkItem::new);
    RegistryObject<BlockItem> INERT_SPAWNER = registerBlockItem64(AMBlocks.INERT_SPAWNER);''')
p=src/"common/spell/component/Rift.java";s=p.read_text(encoding="utf-8")
old="""        // Historical Rift is a real world portal on a block cast.
        // Server executes exactly once; client waits for spawn sync.
        if(level.isClientSide())return SpellCastResult.SUCCESS;"""
new="""        // Historical Rift is a real world portal on normal block casts.
        // Only the corruption RITUAL can dismantle a monster spawner.
        if(level.isClientSide())return SpellCastResult.SUCCESS;"""
if s.count(old)!=1:raise RuntimeError("CP10 Rift comment drift")
s=s.replace(old,new,1)
old="""        if(!(level instanceof net.minecraft.server.level.ServerLevel server))
            return SpellCastResult.EFFECT_FAILED;
        var rift="""
new="""        if(!(level instanceof net.minecraft.server.level.ServerLevel server))
            return SpellCastResult.EFFECT_FAILED;
        // No free spawner destruction: fail when the exact chalk/candle
        // shape or the two original dropped reagents are not present.
        if(server.getBlockState(target.getBlockPos()).is(net.minecraft.world.level.block.Blocks.SPAWNER))
            return com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.EclipseRiftCorruptionRitual.convert(server,target.getBlockPos())
                ?SpellCastResult.SUCCESS:SpellCastResult.EFFECT_FAILED;
        var rift="""
if s.count(old)!=1:raise RuntimeError("CP10 Rift block invoke anchor changed")
p.write_text(s.replace(old,new,1),encoding="utf-8")
assets=root/"src/main/resources/assets/arsmagicalegacy"
model=assets/"models/block/inert_spawner.json"
model.parent.mkdir(parents=True,exist_ok=True)
if model.exists():raise RuntimeError("CP10 inert spawner model duplicate")
model.write_text(json.dumps({"parent":"minecraft:block/cube_all",
       "textures":{"all":"minecraft:block/spawner"}},indent=2)+"\n",encoding="utf-8")
itemmodel=assets/"models/item/inert_spawner.json"
if itemmodel.exists():raise RuntimeError("CP10 inert spawner item model duplicate")
itemmodel.parent.mkdir(parents=True,exist_ok=True)
itemmodel.write_text(json.dumps({"parent":"arsmagicalegacy:block/inert_spawner"},indent=2)+"\n",encoding="utf-8")
blocks=assets/"blockstates/inert_spawner.json"
blocks.parent.mkdir(parents=True,exist_ok=True)
if blocks.exists():raise RuntimeError("CP10 inert spawner blockstate duplicate")
blocks.write_text(json.dumps({"variants":{"":{"model":"arsmagicalegacy:block/inert_spawner"}}},indent=2)+"\n",encoding="utf-8")
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/inert_spawner.json"
loot.parent.mkdir(parents=True,exist_ok=True)
if loot.exists():raise RuntimeError("CP10 inert spawner loot duplicate")
loot.write_text(json.dumps({"type":"minecraft:block","pools":[]},indent=2)+"\n",encoding="utf-8")
for lang,name in (("en_us","Inert Spawner"),("de_de","Inaktiver Spawner")):
    p=assets/"lang"/(lang+".json")
    d=json.loads(p.read_text(encoding="utf-8"))
    d["block.arsmagicalegacy.inert_spawner"]=name
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.195")!=1:raise RuntimeError("CP10 v1.96 follows v1.95")
props.write_text(s.replace("mod_version=1.5.0-restored.195","mod_version=1.5.0-restored.196"),encoding="utf-8")
print("CP10 v1.96 historical NS/WE corruption ritual + two exact dropped reagents, real placeable inert spawner, no free destructive Rift casts")
