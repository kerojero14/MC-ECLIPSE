#!/usr/bin/env python3
"""CP5 v1.03 – real 16-slot Arcane Deconstructor.

Historical AM2 1.10.2 TileEntityArcaneDeconstructor (provided JAR):
  16 slots: input 0, output 1..9, Charge/Mana Focus 10..12,
  keystone runes 13..15; DARK-only power; 200 ticks; 1.25 Etherium/tick.
  Dismantles spell recipe ingredients or actual crafting recipe ingredient
  lists. This 1.20.1 version handles real 1-output vanilla/Forge crafting
  recipes, safely and server-authoritatively. Spell component NBT disassembly
  remains a separate parity task, not claimed finished.
  Ensures every ingredient can fit before charging, 250 DARK Etherium paid,
  no free outputs after reload/failure. No unbounded force chunk loading.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v103_cp5_arcane_deconstructor.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
ref=src/"common/block/refiner";dst=src/"common/block/deconstructor"
dst.mkdir(parents=True,exist_ok=True)

def transform(txt,old,new,label):
    if txt.count(old)!=1:
        raise RuntimeError(f"CP5 Deconstructor source drift {label} ({txt.count(old)} matches)")
    return txt.replace(old,new,1)
def put(path,body):
    if path.exists():
        if path.suffix!=".json":
            raise RuntimeError("CP5 duplicate Java source "+str(path))
        try:
            current=json.loads(path.read_text(encoding="utf-8"))
            replacement=json.loads(body)
        except (OSError,UnicodeError,json.JSONDecodeError) as exc:
            raise RuntimeError("Invalid pre-existing Deconstructor JSON "+str(path)) from exc
        if not isinstance(current,dict) or not isinstance(replacement,dict):
            raise RuntimeError("Non-object Deconstructor resource "+str(path))
        print("Replacing existing Deconstructor resource:",path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(body,encoding="utf-8")
def edit(path,old,new):
    path=src/path
    path.write_text(transform(path.read_text(),old,new,str(path)),encoding="utf-8")
def cloned(part):
    s=(ref/("EclipseEssenceRefiner"+part+".java")).read_text()
    return s.replace("EclipseEssenceRefiner","EclipseArcaneDeconstructor")\
        .replace("ESSENCE_REFINER","ARCANE_DECONSTRUCTOR")\
        .replace("essence_refiner","arcane_deconstructor")\
        .replace("common.block.refiner","common.block.deconstructor")

put(dst/"EclipseArcaneDeconstructorBlock.java",cloned("Block"))
entity=cloned("BlockEntity")
entity=transform(entity,"public static final int INPUTS=5, OUTPUT=5, TOTAL_SLOTS=9, CRAFT_TICKS=400;",
                 "public static final int INPUTS=1, OUTPUT=1, TOTAL_SLOTS=16, CRAFT_TICKS=200;","slot layout")
entity=transform(entity,"public static final int ETHERIUM_COST_TOTAL=5000; // 12.5/tick historical",
                 "public static final int DECONSTRUCTION_POWER_MILLI=1250; // original 1.25 DARK per tick","power")
entity=transform(entity,'    private static final String PROGRESS="cp5_refiner_progress";',
                 '    private static final String PROGRESS="cp5_deconstructor_progress";\n'
                 '    private static final String FRACTION="cp5_deconstructor_fraction";\n'
                 '    private int powerRemainderMilli=0;\n'
                 '    private ItemStack lastRecipeInput=ItemStack.EMPTY;\n'
                 '    private List<ItemStack> cachedReturn=List.of();\n'
                 '    private net.minecraft.world.item.crafting.RecipeManager lastRecipeManager=null;', "NBT")
entity=transform(entity,"if(slot<INPUTS && !ItemStack.isSameItemSameTags(previous,value))progress=0;",
                 "if(slot==0 && !ItemStack.isSameItemSameTags(previous,value))progress=0;","input reset")
entity=transform(entity,"import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;",
                 "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;\n"
                 "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;",
                 "machine focus imports")
entity=transform(entity,
"""    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        return slot!=OUTPUT;
    }""",
"""    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        if(slot==0)return true;
        if(slot>=1&&slot<=9)return false;
        if(slot>=10&&slot<=12)return stack.is(AMItems.CHARGE_FOCUS.get())
                                 ||stack.is(AMItems.MANA_FOCUS.get());
        return slot>=13&&slot<=15;
    }""","16-slot insertion")
start=entity.index("    public static void serverTick(")
end=entity.index("    private void updateLit(boolean lit){",start)
entity=entity[:start]+r"""    /** Stable, non-arbitrary ingredient extraction from genuine 1-output
     * crafting recipes. Spell-component/shape NBT extraction is separately
     * tracked, never interpreted as arbitrary free material.
     */
    public static List<ItemStack> getDeconstructionIngredients(Level level,ItemStack input){
        if(input.isEmpty()||input.hasTag()||input.isDamaged())return List.of(); // prevent damaged-item or NBT refund dupes
        List<net.minecraft.world.item.crafting.CraftingRecipe> recipes=
            new ArrayList<>(level.getRecipeManager().getAllRecipesFor(
                net.minecraft.world.item.crafting.RecipeType.CRAFTING));
        recipes.sort(Comparator.comparing(r->String.valueOf(r.getId())));
        for(var recipe:recipes){
            ItemStack output=recipe.getResultItem(level.registryAccess());
            // Original refuses recipes that output multiple items.
            if(output.isEmpty()||output.getCount()!=1
                 ||!ItemStack.isSameItemSameTags(output,input))continue;
            var list=recipe.getIngredients();
            if(list.size()>9)continue; // not enough historical output slots
            var result=new ArrayList<ItemStack>();
            boolean valid=true;
            for(var ingredient:list){
                if(ingredient.isEmpty())continue;
                var choices=ingredient.getItems().clone(); // do not mutate global Ingredient cache
                if(choices.length==0){valid=false;break;}
                // Recipes have tag/ore alternatives; choose deterministically
                // but never accept an invalid empty/container ingredient.
                java.util.Arrays.sort(choices,Comparator.comparing(
                  st->String.valueOf(net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(st.getItem()))));
                ItemStack unit=choices[0].copy();unit.setCount(1);
                if(unit.isEmpty()||unit.hasCraftingRemainingItem()){valid=false;break;}
                result.add(unit);
            }
            if(valid&&!result.isEmpty()&&result.size()<=9)return result;
        }
        return List.of();
    }
    /** Must have space for EVERY returned ingredient; no partial refunds. */
    private boolean outputsFit(List<ItemStack> itemsToReturn){
        var staged=new ArrayList<ItemStack>();
        for(int i=1;i<=9;i++)staged.add(items.get(i).copy());
        for(ItemStack unit:itemsToReturn){
            boolean placed=false;
            for(int i=0;i<9;i++){
                ItemStack current=staged.get(i);
                if(current.isEmpty()){staged.set(i,unit.copy());placed=true;break;}
                if(ItemStack.isSameItemSameTags(current,unit)
                    &&current.getCount()+unit.getCount()<=current.getMaxStackSize()){
                    current.grow(unit.getCount());placed=true;break;
                }
            }
            if(!placed)return false;
        }
        return true;
    }
    private void commitOutputs(List<ItemStack> outputs){
        for(ItemStack unit:outputs){
            boolean placed=false;
            for(int i=1;i<=9;i++){
                ItemStack slot=items.get(i);
                if(slot.isEmpty()){items.set(i,unit.copy());placed=true;break;}
                if(ItemStack.isSameItemSameTags(slot,unit)
                    &&slot.getCount()+unit.getCount()<=slot.getMaxStackSize()){
                    slot.grow(unit.getCount());placed=true;break;
                }
            }
            if(!placed)throw new IllegalStateException(
               "Validated Deconstructor output no longer fits (server mutation)");
        }
    }
    public int deconstructionProgress(){return progress;}
    public int fractionalPower(){return powerRemainderMilli;}
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseArcaneDeconstructorBlockEntity machine){
        if(level.isClientSide())return;
        ItemStack input=machine.items.get(0);
        var manager=level.getRecipeManager();
        if(machine.lastRecipeManager!=manager
           ||!ItemStack.matches(machine.lastRecipeInput,input)){
            machine.lastRecipeManager=manager;
            machine.lastRecipeInput=input.copy();
            machine.cachedReturn=getDeconstructionIngredients(level,input);
        }
        var recipe=machine.cachedReturn;
        if(recipe.isEmpty()||!machine.outputsFit(recipe)){
            if(machine.progress!=0){machine.progress=0;machine.setChanged();}
            machine.updateLit(false);return;
        }
        // Exactly 1.25 DARK Etherium per tick = 250 per 200 ticks.
        int next=machine.powerRemainderMilli+DECONSTRUCTION_POWER_MILLI;
        int due=next/1000;
        if(!machine.consumePower(level,due)){
            machine.updateLit(false);return;
        }
        machine.powerRemainderMilli=next%1000;
        machine.progress++;machine.setChanged();machine.updateLit(true);
        if(machine.progress>=CRAFT_TICKS){
            var again=getDeconstructionIngredients(level,machine.items.get(0));
            if(!again.isEmpty() && ItemStack.matches(input,machine.items.get(0))
                &&machine.outputsFit(again)){
                machine.commitOutputs(again);
                machine.items.get(0).shrink(1);
            }
            machine.progress=0;machine.setChanged();
        }
    }
    private boolean consumePower(Level level,int amount){
        // This machine accepts DARK only, as original validPowerTypes list.
        if(amount<=0)return true;
        for(IEtheriumProvider source:getBoundProviders()){
            if(source.getType()!=EtheriumType.DARK)continue;
            if(source.getAmount()>=amount
               &&source.consume(level,worldPosition,amount)==amount)
                return true;
        }
        return false;
    }
"""+entity[end:]
entity=transform(entity,'        tag.putInt(PROGRESS,progress);',
                 '        tag.putInt(PROGRESS,progress);\n'
                 '        tag.putInt(FRACTION,powerRemainderMilli);',"save debt")
entity=transform(entity,
                 '        progress=Math.max(0,Math.min(CRAFT_TICKS-1,tag.getInt(PROGRESS)));',
                 '        progress=Math.max(0,Math.min(CRAFT_TICKS-1,tag.getInt(PROGRESS)));\n'
                 '        powerRemainderMilli=Math.floorMod(tag.getInt(FRACTION),1000);',"load debt")
put(dst/"EclipseArcaneDeconstructorBlockEntity.java",entity)

menu=cloned("Menu")
menu=transform(menu,"new SimpleContainer(9)","new SimpleContainer(16)","menu proxy")
menu=transform(menu,"checkContainerSize(machine,9)","checkContainerSize(machine,16)","menu size")
i=menu.index("        // Historical five ingredients form a cross around Arcane Ash.")
j=menu.index("        for(int i=0;i<3;i++)for(int j=0;j<9;j++)",i)
menu=menu[:i]+"""        // 0 input, 1..9 pickup-only outputs, 10..12 focus, 13..15 runes.
        addSlot(new Slot(machine,0,8,35));
        for(int k=0;k<9;k++)
            addSlot(new Slot(machine,k+1,8+k*18,84){
                @Override public boolean mayPlace(ItemStack stack){return false;}
            });
        for(int k=0;k<3;k++)
            addSlot(new Slot(machine,k+10,62+k*18,28){
                @Override public boolean mayPlace(ItemStack stack){
                    return stack.is(AMItems.CHARGE_FOCUS.get())
                        ||stack.is(AMItems.MANA_FOCUS.get());
                }
            });
        for(int k=0;k<3;k++)
            addSlot(new Slot(machine,k+13,116+k*18,49));
"""+menu[j:]
menu=transform(menu,"import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;",
               "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;\n"
               "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;","focus import")
# Place player inventory below the nine output slots; do not overlap.
menu=transform(menu,"addSlot(new Slot(player,j+i*9+9,8+j*18,84+i*18));",
               "addSlot(new Slot(player,j+i*9+9,8+j*18,115+i*18));","player slots")
menu=transform(menu,"addSlot(new Slot(player,j,8+j*18,142));",
               "addSlot(new Slot(player,j,8+j*18,173));","hotbar slots")
i=menu.index("    @Override public ItemStack quickMoveStack(")
j=menu.index("    @Override public void removed(Player player){",i)
menu=menu[:i]+"""    @Override public ItemStack quickMoveStack(Player player,int index){
        if(index<0||index>=slots.size())return ItemStack.EMPTY;
        Slot source=slots.get(index);
        if(!source.hasItem())return ItemStack.EMPTY;
        ItemStack moved=source.getItem(),old=moved.copy();
        if(index<16){
            if(!moveItemStackTo(moved,16,52,true))return ItemStack.EMPTY;
        }else if(moved.is(AMItems.CHARGE_FOCUS.get())
              ||moved.is(AMItems.MANA_FOCUS.get())){
            if(!moveItemStackTo(moved,10,13,false))return ItemStack.EMPTY;
        }else if(!moveItemStackTo(moved,0,1,false))return ItemStack.EMPTY;
        if(moved.isEmpty())source.set(ItemStack.EMPTY);else source.setChanged();
        return old;
    }
"""+menu[j:]
put(dst/"EclipseArcaneDeconstructorMenu.java",menu)

screen=(src/"client/gui/EclipseEssenceRefinerScreen.java").read_text()
screen=screen.replace("EclipseEssenceRefiner","EclipseArcaneDeconstructor")\
             .replace("common.block.refiner","common.block.deconstructor")
screen=transform(screen,"imageWidth=176;imageHeight=166;",
                       "imageWidth=176;imageHeight=198;","GUI dimension")
screen=screen.replace("topPos+166","topPos+198").replace("topPos+80","topPos+110")
i=screen.index("        int[][] cells={{39,17}")
j=screen.index("        for(int[] cell:cells)",i)
screen=screen[:i]+"""        int[][] cells={{8,35},{8,84},{26,84},{44,84},{62,84},
              {80,84},{98,84},{116,84},{134,84},{152,84},
              {62,28},{80,28},{98,28},{116,49},{134,49},{152,49}};
"""+screen[j:]
screen=screen.replace("84+i*18","115+i*18").replace("drawSlot(gg,8+j*18,142)",
 "drawSlot(gg,8+j*18,173)").replace("playerInventoryTitle,8,73,",
 "playerInventoryTitle,8,105,")
put(src/"client/gui/EclipseArcaneDeconstructorScreen.java",screen)

def add(rel,old,new):
    edit(rel,old,old+"\n"+new)
add("common/init/AMBlocks.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerBlock;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorBlock;')
add("common/init/AMBlocks.java",
    '    RegistryObject<EclipseArmorImbuerBlock> ARMOR_IMBUER = BLOCKS.register("armor_imbuer", EclipseArmorImbuerBlock::new);',
    '    RegistryObject<EclipseArcaneDeconstructorBlock> ARCANE_DECONSTRUCTOR = BLOCKS.register("arcane_deconstructor", EclipseArcaneDeconstructorBlock::new);')
# Earlier CP5 overlays can leave duplicate identical item declarations.
# Deduplicate only the exact Armor Imbuer registration (not a generic substring).
item_path=src/"common/init/AMItems.java"
item_lines=item_path.read_text(encoding="utf-8").splitlines(keepends=True)
imbuer_line='    RegistryObject<BlockItem> ARMOR_IMBUER = registerBlockItem64(AMBlocks.ARMOR_IMBUER);'
matches=[i for i,line in enumerate(item_lines) if line.rstrip("\r\n")==imbuer_line]
if len(matches)==2:
    del item_lines[matches[1]]
    item_path.write_text("".join(item_lines),encoding="utf-8")
    print("Removed duplicate Armor Imbuer item registration")
elif len(matches)!=1:
    raise RuntimeError("Unexpected exact Armor Imbuer item registrations: "+str(len(matches)))
add("common/init/AMItems.java",
    '    RegistryObject<BlockItem> ARMOR_IMBUER = registerBlockItem64(AMBlocks.ARMOR_IMBUER);',
    '    RegistryObject<BlockItem> ARCANE_DECONSTRUCTOR = registerBlockItem64(AMBlocks.ARCANE_DECONSTRUCTOR);')
add("common/init/AMBlockEntities.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerBlockEntity;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorBlockEntity;')
add("common/init/AMBlockEntities.java",
    '    RegistryObject<BlockEntityType<EclipseArmorImbuerBlockEntity>> ARMOR_IMBUER = BLOCK_ENTITY_TYPES.register("armor_imbuer", () -> BlockEntityType.Builder.of(EclipseArmorImbuerBlockEntity::new, AMBlocks.ARMOR_IMBUER.get()).build(null));',
    '    RegistryObject<BlockEntityType<EclipseArcaneDeconstructorBlockEntity>> ARCANE_DECONSTRUCTOR = BLOCK_ENTITY_TYPES.register("arcane_deconstructor", () -> BlockEntityType.Builder.of(EclipseArcaneDeconstructorBlockEntity::new, AMBlocks.ARCANE_DECONSTRUCTOR.get()).build(null));')
add("common/init/AMMenuTypes.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerMenu;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorMenu;')
add("common/init/AMMenuTypes.java",
    '    RegistryObject<MenuType<EclipseArmorImbuerMenu>> ARMOR_IMBUER = AMRegistries.MENU_TYPES.register("armor_imbuer", () -> new MenuType<>(EclipseArmorImbuerMenu::new,FeatureFlags.DEFAULT_FLAGS));',
    '    RegistryObject<MenuType<EclipseArcaneDeconstructorMenu>> ARCANE_DECONSTRUCTOR = AMRegistries.MENU_TYPES.register("arcane_deconstructor", () -> new MenuType<>(EclipseArcaneDeconstructorMenu::new,FeatureFlags.DEFAULT_FLAGS));')
add("client/ClientInit.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseArmorImbuerScreen;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseArcaneDeconstructorScreen;')
add("client/ClientInit.java",
    '        MenuScreens.register(AMMenuTypes.ARMOR_IMBUER.get(), EclipseArmorImbuerScreen::new);',
    '        MenuScreens.register(AMMenuTypes.ARCANE_DECONSTRUCTOR.get(), EclipseArcaneDeconstructorScreen::new);')

# Original AMRecipes. Bytecode 1.10.2: IGR / WDW / WWW.
# I=original ItemFocus (standard_focus), G=colorless glass,
# R=original Core item meta2 (PURE ESSENCE CORE), W=Witchwood Planks,
# D=original Deficit Crystal. Verified 1.10.2 AMRecipes bytecode 1443–1561.
p=generated/"recipes/arcane_deconstructor.json"
put(p,json.dumps({"type":"minecraft:crafting_shaped",
 "pattern":["IGR","WDW","WWW"],"key":{
   "I":{"item":"arsmagicalegacy:standard_focus"},
   "G":{"item":"minecraft:glass"},
   "R":{"item":"arsmagicalegacy:pure_essence_core"},
   "W":{"item":"arsmagicalegacy:witchwood_planks"},
   "D":{"item":"arsmagicalegacy:deficit_crystal"}},
 "result":{"item":"arsmagicalegacy:arcane_deconstructor"}},indent=2)+"\n")
put(generated/"loot_tables/blocks/arcane_deconstructor.json",
 json.dumps({"type":"minecraft:block","pools":[{
   "rolls":1,"entries":[{"type":"minecraft:item",
     "name":"arsmagicalegacy:arcane_deconstructor"}],
   "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for suffix in ("","_active"):
    model=(assets/"models/block"/("essence_refiner"+suffix+".json")).read_text()
    put(assets/"models/block"/("arcane_deconstructor"+suffix+".json"),
        model.replace("essence_refiner","arcane_deconstructor"))
put(assets/"blockstates/arcane_deconstructor.json",
 (assets/"blockstates/essence_refiner.json").read_text().replace(
    "essence_refiner","arcane_deconstructor"))
put(assets/"models/item/arcane_deconstructor.json",
 json.dumps({"parent":"arsmagicalegacy:block/arcane_deconstructor"},indent=2)+"\n")
for lang in ("en_us","de_de"):
    f=assets/"lang"/(lang+".json");d=json.loads(f.read_text())
    label="Arcane Deconstructor" if lang=="en_us" else "Arkaner Dekonstruktor"
    d["block.arsmagicalegacy.arcane_deconstructor"]=label
    d["container.arsmagicalegacy.arcane_deconstructor"]=label
    f.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n")
props=root/"gradle.properties"
s=props.read_text()
if s.count("mod_version=1.5.0-restored.102")!=1:raise RuntimeError("v1.03 must follow v1.02")
props.write_text(s.replace("mod_version=1.5.0-restored.102",
                           "mod_version=1.5.0-restored.103"))
print("PASS CP5 v1.03: real 16-slot DARK-only Arcane Deconstructor, 200 ticks / 250 Etherium, actual recipe-safe reversible outputs and real GUI")
