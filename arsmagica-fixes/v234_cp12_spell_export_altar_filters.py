#!/usr/bin/env python3
"""CP12 v2.34 – original Crystal Marker Spell Export auto-filter,
backed by real v1.20.1 AltarCoreBlockEntity/IngredientSpellIngredient.

Original 1.10.2 TileEntityCrystalMarkerSpellExport:
- scan for Crafting Altar in 21x21x21 area every 600 ticks;
- recalculate filter items every 100 ticks from crafting altars'
  getNextPlannedItem;
- only altars that are actively crafting contribute.
The 1.20.1 altar exposes getRecipe/getCurrentIngredient and stores
an IngredientSpellIngredient; items may be tag alternatives, so use
deterministic first candidate as actual physical filter sample.
No distant chunk loading, no fake EtheriumIngredient item fallback.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v234_cp12_spell_export_altar_filters.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(relative,old,new):
 p=java/relative;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP12 v234 source anchor "+relative+": "+repr(old[:100])+" count="+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")

# The modern altar's crafting flag is private. Expose a read-only getter
# instead of using unsafe Forge reflection or inferring active state.
patch("common/block/altar/AltarCoreBlockEntity.java",
      "    private boolean isCrafting;",
      """    private boolean isCrafting;
    /** CP12 legacy Crystal Marker requires this original active-state flag. */
    public boolean cp12IsCrafting(){return isCrafting;}""")
patch("common/block/crystal/EclipseCrystalMarkerBlock.java",
      "return type==3||type==4||type==5||type==6;",
      "return type==3||type==4||type==5||type==6||type==8;")
patch("common/block/crystal/EclipseCrystalMarkerBlock.java",
      "    @Nullable @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){",
      """    @Nullable @Override public <T extends BlockEntity> net.minecraft.world.level.block.entity.BlockEntityTicker<T>
       getTicker(Level level,BlockState state,net.minecraft.world.level.block.entity.BlockEntityType<T> type){
        return level.isClientSide()?null:createTickerHelper(type,
            AMBlockEntities.CRYSTAL_MARKER.get(),EclipseCrystalMarkerBlockEntity::serverTick);
    }
    @Nullable @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){""")

# Modern block entity retains marker filters and last-validated altar list.
# Filter gets actively cleared when crafting stops, ensuring obsolete
# materials are no longer requested by the item transporter.
patch("common/block/crystal/EclipseCrystalMarkerBlockEntity.java",
      "    private BlockPos habitatPos;",
      """    private BlockPos habitatPos;
    private final java.util.ArrayList<BlockPos> spellExportAltars=new java.util.ArrayList<>();
    private long lastSpellExportScan=-600L;""")
patch("common/block/crystal/EclipseCrystalMarkerBlockEntity.java",
      "    public BlockPos habitatPos(){return habitatPos;}",
      """    public BlockPos habitatPos(){return habitatPos;}
    public static final int SPELL_EXPORT_RESCAN=600;
    public static final int SPELL_EXPORT_UPDATE=100;
    public int cachedAltarCount(){return spellExportAltars.size();}
    /** Vanilla tag/ore ingredients may provide alternate inputs; use
     * the first deterministic candidate, not a made-up item for Etherium.
     */
    public static ItemStack previewNextIngredient(
        com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellIngredient next){
        if(!(next instanceof
            com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient ingredient))
            return ItemStack.EMPTY;
        ItemStack[] choices=ingredient.ingredient().getItems();
        if(choices.length==0||choices[0].isEmpty())return ItemStack.EMPTY;
        ItemStack output=choices[0].copy();
        output.setCount(Math.max(1,Math.min(64,ingredient.count())));
        return output;
    }
    /** Only loaded AltarCoreBlockEntities within ORIGINAL +/-10 box.
     * No new chunk generation, scanning is amortized every 600 ticks.
     */
    private void scanForSpellExportAltars(ServerLevel server){
        spellExportAltars.clear();
        final int range=10;
        for(int cx=(worldPosition.getX()-range)>>4;
            cx<=(worldPosition.getX()+range)>>4;cx++)
        for(int cz=(worldPosition.getZ()-range)>>4;
            cz<=(worldPosition.getZ()+range)>>4;cz++){
            BlockPos chunkProbe=new BlockPos(cx<<4,worldPosition.getY(),cz<<4);
            if(!server.hasChunkAt(chunkProbe))continue;
            var chunk=server.getChunk(cx,cz,
                net.minecraft.world.level.chunk.ChunkStatus.FULL,false);
            if(chunk==null)continue;
            for(BlockPos candidate:chunk.getBlockEntitiesPos()){
                if(candidate.equals(worldPosition)
                    ||Math.abs(candidate.getX()-worldPosition.getX())>range
                    ||Math.abs(candidate.getY()-worldPosition.getY())>range
                    ||Math.abs(candidate.getZ()-worldPosition.getZ())>range
                    ||!server.hasChunkAt(candidate))continue;
                if(server.getBlockEntity(candidate) instanceof
                  com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.AltarCoreBlockEntity){
                    spellExportAltars.add(candidate.immutable());
                }
            }
        }
        spellExportAltars.sort(java.util.Comparator.comparingLong(BlockPos::asLong));
        // The marker only has NINE ghost slots.
        if(spellExportAltars.size()>FILTER_SIZE)
            spellExportAltars.subList(FILTER_SIZE,spellExportAltars.size()).clear();
    }
    public void refreshSpellExportFilters(ServerLevel server){
        if(type()!=8)return;
        java.util.ArrayList<ItemStack> nextItems=new java.util.ArrayList<>();
        for(BlockPos candidate:spellExportAltars){
            if(!server.hasChunkAt(candidate))continue;
            if(!(server.getBlockEntity(candidate) instanceof
               com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.AltarCoreBlockEntity altar)
               ||!altar.cp12IsCrafting())continue;
            var queue=altar.getRecipe();
            if(queue==null||queue.isEmpty())continue;
            ItemStack sample=previewNextIngredient(altar.getCurrentIngredient());
            if(sample.isEmpty())continue;
            nextItems.add(sample);
            if(nextItems.size()>=FILTER_SIZE)break;
        }
        for(int i=0;i<FILTER_SIZE;i++){
            ItemStack next=i<nextItems.size()?nextItems.get(i):ItemStack.EMPTY;
            ItemStack previous=filters.getStackInSlot(i);
            if(!ItemStack.matches(previous,next))
                filters.setStackInSlot(i,next);
        }
    }
    public static void serverTick(net.minecraft.world.level.Level level,BlockPos pos,
          BlockState state,EclipseCrystalMarkerBlockEntity marker){
        if(!(level instanceof ServerLevel server)
            ||state.getValue(EclipseCrystalMarkerBlock.TYPE)!=8)return;
        long now=server.getGameTime();
        if(marker.lastSpellExportScan<0
           ||now-marker.lastSpellExportScan>=SPELL_EXPORT_RESCAN){
            marker.scanForSpellExportAltars(server);
            marker.lastSpellExportScan=now;
        }
        if(Math.floorMod(now+pos.asLong(),SPELL_EXPORT_UPDATE)==0)
            marker.refreshSpellExportFilters(server);
    }""")

# Saved filter items already persisted by marker NBT in v225; the live
# Altar list is deliberately NOT saved to prevent cross-dimension stale
# references or forced chunk loads after reload.
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.233")!=1:raise RuntimeError("v2.34 follows v2.33")
props.write_text(s.replace("mod_version=1.5.0-restored.233",
                           "mod_version=1.5.0-restored.234"),encoding="utf-8")
print("CP12 v2.34 Spell Export auto-filter 600/100 ticks for actual crafting AltarCore, source only")
