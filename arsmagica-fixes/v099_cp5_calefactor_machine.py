#!/usr/bin/env python3
"""CP5 v0.99: playable historical Calefactor sourced from CP5 Refiner lifecycle.

Verified against user's ArsMagica2-1.10.2-1.5.1-19.jar
TileEntityCalefactor: 9 inventory slots (0 input, 1 output, 2..8 foci);
base cookTime=220 ticks, base power=0.85 Etherium/tick;
Charge Focus halves cook time but multiplies power/tick by 2.25;
Mana Focus halves Etherium per tick.
No fuels/vanilla burn ticks; use actual Forge SMELTING recipe registry.
Persist integer millietherium fraction across cycles and server reload.
Avoid fraudulent completion if power disconnects, output changes or recipe gone.
This layer uses the already installed v0.98 Essence Refiner classes for
container/capability/menu implementations and strictly audits source anchors.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v099_cp5_calefactor_machine.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
ref=java/"common/block/refiner"
dst=java/"common/block/calefactor"
dst.mkdir(parents=True,exist_ok=True)
def replace_once(text,old,new,where):
    if text.count(old)!=1:raise RuntimeError(f"Calefactor source drift {where}: {text.count(old)} {old[:85]}")
    return text.replace(old,new,1)
def edit(rel,anchor,replacement):
    path=java/rel
    path.write_text(replace_once(path.read_text(encoding="utf-8"),anchor,replacement,rel),encoding="utf-8")
def clone(name):
    old=ref/("EclipseEssenceRefiner"+name+".java")
    if not old.exists():raise RuntimeError("Refiner original installed source missing: "+str(old))
    s=old.read_text(encoding="utf-8")
    s=s.replace("EclipseEssenceRefiner","EclipseCalefactor")
    s=s.replace("ESSENCE_REFINER","CALEFACTOR")
    s=s.replace("essence_refiner","calefactor")
    s=s.replace("common.block.refiner","common.block.calefactor")
    target=dst/("EclipseCalefactor"+name+".java")
    if target.exists():raise RuntimeError("Duplicate Calefactor machine "+str(target))
    return target,s

block,s=clone("Block")
# Identical Forge block lifecycle, drop inventory on removal, real ticker,
# power Wrench interaction and openMenu on empty hand.
s=s.replace("EclipseCalefactorBlockEntity", "EclipseCalefactorBlockEntity")
block.write_text(s,encoding="utf-8")

be,s=clone("BlockEntity")
s=replace_once(s,
    "public static final int INPUTS=5, OUTPUT=5, TOTAL_SLOTS=9, CRAFT_TICKS=400;",
    "public static final int INPUTS=1, OUTPUT=1, TOTAL_SLOTS=9, CRAFT_TICKS=220;",
    "Calefactor slot layout")
s=replace_once(s,
    "public static final int ETHERIUM_COST_TOTAL=5000; // 12.5/tick historical",
    "public static final int BASE_POWER_MILLI_PER_TICK=850; // original 0.85 Etherium/tick",
    "Calefactor Etherium cost")
s=replace_once(s,
    '    private static final String PROGRESS="cp5_refiner_progress";',
    '    private static final String PROGRESS="cp5_calefactor_progress";\n'
    '    private static final String FRACTION="cp5_calefactor_millietherium";\n'
    '    private int remainderMilli=0;',
    "Calefactor NBT state")
s=replace_once(s,
    "case 0->progress;case 1->CRAFT_TICKS;default->0;",
    "case 0->progress;case 1->getModifiedCookTime();default->0;",
    "Calefactor screen progress")
s=replace_once(s,
    """    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        return slot!=OUTPUT;
    }""",
    """    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        if(slot==OUTPUT)return false;
        if(slot>=2)return stack.is(AMItems.CHARGE_FOCUS.get())
                         ||stack.is(AMItems.MANA_FOCUS.get());
        return true;
    }""","Calefactor focus slot restriction")
s=replace_once(s,
    "if(slot<INPUTS && !ItemStack.isSameItemSameTags(previous,value))progress=0;",
    "if(slot!=OUTPUT && !ItemStack.isSameItemSameTags(previous,value))progress=0;",
    "Calefactor focus update")
start=s.index("    public static void serverTick(")
end=s.index("    private boolean outputFits(",start)
s=s[:start]+r"""    /** Original ChargeFocus: 220 * 0.5^charges;
     * original ManaFocus: .85 * 0.5^mana;
     * ChargeFocus power penalty: 2.25^charges.
     * An invalid/unavailable Charge Focus is never interpreted as a Mana Focus.
     */
    public int focusCount(net.minecraft.world.item.Item focus){
        int count=0;
        for(int slot=2;slot<TOTAL_SLOTS;slot++)
            if(items.get(slot).is(focus))count++;
        return count;
    }
    public int getModifiedCookTime(){
        int charges=focusCount(AMItems.CHARGE_FOCUS.get());
        return Math.max(1,(int)(CRAFT_TICKS*Math.pow(0.5d,charges)));
    }
    public int powerPerTickMilli(){
        int charge=focusCount(AMItems.CHARGE_FOCUS.get());
        int mana=focusCount(AMItems.MANA_FOCUS.get());
        return Math.max(1,(int)Math.round(BASE_POWER_MILLI_PER_TICK
            *Math.pow(2.25d,charge)*Math.pow(.5d,mana)));
    }
    public int remainderMilli(){return remainderMilli;}
    private ItemStack smeltResult(Level level){
        var recipe=level.getRecipeManager().getRecipeFor(
            net.minecraft.world.item.crafting.RecipeType.SMELTING,this,level);
        return recipe.isEmpty()?ItemStack.EMPTY:
            recipe.get().assemble(this,level.registryAccess());
    }
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseCalefactorBlockEntity machine){
        if(level.isClientSide())return;
        ItemStack input=machine.items.get(0);
        ItemStack output=input.isEmpty()?ItemStack.EMPTY:machine.smeltResult(level);
        if(output.isEmpty()||!machine.outputFits(output)){
            if(machine.progress!=0){machine.progress=0;machine.setChanged();}
            machine.updateLit(false);
            return;
        }
        // Store fractional charges PER MACHINE, including across different
        // recipes and focus changes: disconnecting/restarting never erases
        // debt or grants repeated free first ticks.
        int milli=machine.powerPerTickMilli();
        int next=machine.remainderMilli+milli;
        int due=next/1000;
        if(due>0&&!machine.consumePower(level,due)){
            machine.updateLit(false);
            return;
        }
        machine.remainderMilli=next%1000;
        machine.progress++;
        machine.setChanged();
        machine.updateLit(true);
        if(machine.progress>=machine.getModifiedCookTime()){
            // Recheck recipe and output at commit time; consumes ONLY once.
            ItemStack fresh=machine.smeltResult(level);
            if(!fresh.isEmpty()
               &&ItemStack.isSameItemSameTags(fresh,output)
               &&machine.outputFits(fresh)
               &&!machine.items.get(0).isEmpty()){
                machine.items.get(0).shrink(1);
                ItemStack existing=machine.items.get(OUTPUT);
                if(existing.isEmpty())machine.items.set(OUTPUT,fresh.copy());
                else existing.grow(fresh.getCount());
            }
            machine.progress=0;
            machine.setChanged();
        }
    }
""" +s[end:]
start=s.index("    private boolean consumePower(Level level,int amount){")
end=s.index("    private void updateLit(boolean lit){",start)
s=s[:start]+r"""    /** A partial provider deduction is never accepted as a complete tick. */
    private boolean consumePower(Level level,int amount){
        if(amount<=0)return true;
        for(IEtheriumProvider source:getBoundProviders()){
            if(source.getType()!=EtheriumType.NEUTRAL &&
               source.getType()!=EtheriumType.DARK &&
               source.getType()!=EtheriumType.LIGHT)continue;
            if(source.getAmount()<amount)continue;
            if(source.consume(level,worldPosition,amount)==amount)return true;
        }
        return false;
    }
"""+s[end:]
s=replace_once(s,
    "        tag.putInt(PROGRESS,progress);",
    "        tag.putInt(PROGRESS,progress);\n"
    "        tag.putInt(FRACTION,remainderMilli);",
    "Calefactor NBT save")
s=replace_once(s,
    "        progress=Math.max(0,Math.min(CRAFT_TICKS-1,tag.getInt(PROGRESS)));",
    "        progress=Math.max(0,Math.min(CRAFT_TICKS-1,tag.getInt(PROGRESS)));\n"
    "        remainderMilli=Math.floorMod(tag.getInt(FRACTION),1000);",
    "Calefactor NBT load")
s=replace_once(s,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;",
    "Calefactor focus imports")
be.write_text(s,encoding="utf-8")

menu,s=clone("Menu")
first=s.index("        // Historical five ingredients form a cross around Arcane Ash.")
last=s.index("        for(int i=0;i<3;i++)for(int j=0;j<9;j++)",first)
s=s[:first]+"""        // Exact 9 historical slots: one furnace input, one output,
        // seven Charge / Mana focus sockets.
        addSlot(new Slot(machine,0,51,35));
        addSlot(new Slot(machine,1,116,35){
            @Override public boolean mayPlace(ItemStack stack){return false;}
        });
        for(int slot=2;slot<9;slot++)
            addSlot(new Slot(machine,slot,18+(slot-2)*21,61){
                @Override public boolean mayPlace(ItemStack stack){
                    return stack.is(AMItems.CHARGE_FOCUS.get())
                        || stack.is(AMItems.MANA_FOCUS.get());
                }
            });
"""+s[last:]
s=replace_once(s,"moveItemStackTo(moving,0,5,false)",
    "moveItemStackTo(moving,0,1,false)","Calefactor shift click")
s=replace_once(s,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;",
    "Calefactor focus menu imports")
menu.write_text(s,encoding="utf-8")

screen_src=java/"client/gui/EclipseEssenceRefinerScreen.java"
screen=java/"client/gui/EclipseCalefactorScreen.java"
s=screen_src.read_text(encoding="utf-8")
s=s.replace("EclipseEssenceRefiner","EclipseCalefactor").replace(
    "common.block.refiner","common.block.calefactor")
a=s.index('        int[][] cells={{39,17}')
b=s.index('        for(int[] cell:cells)',a)
s=s[:a]+"""        int[][] cells={{51,35},{116,35},{18,61},{39,61},{60,61},
                        {81,61},{102,61},{123,61},{144,61}};
"""+s[b:]
screen.write_text(s,encoding="utf-8")

# Crafting data / creative registry - all real Forge items and BEs.
edit("common/init/AMBlocks.java",
    '    RegistryObject<EclipseEssenceRefinerBlock> ESSENCE_REFINER = BLOCKS.register("essence_refiner", EclipseEssenceRefinerBlock::new);',
    '    RegistryObject<EclipseEssenceRefinerBlock> ESSENCE_REFINER = BLOCKS.register("essence_refiner", EclipseEssenceRefinerBlock::new);\n'
    '    RegistryObject<EclipseCalefactorBlock> CALEFACTOR = BLOCKS.register("calefactor", EclipseCalefactorBlock::new);')
edit("common/init/AMBlocks.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlock;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlock;\n'
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlock;')
# Some earlier overlays added the Refiner item registration twice.
# Deduplicate only the exact whole declaration (never a similarly named
# registry entry), otherwise Forge would fail on the duplicate field.
item_path=java/"common/init/AMItems.java"
item_source=item_path.read_text(encoding="utf-8")
refiner_line='    RegistryObject<BlockItem> ESSENCE_REFINER = registerBlockItem64(AMBlocks.ESSENCE_REFINER);'
lines=item_source.splitlines(keepends=True)
matches=[i for i,line in enumerate(lines) if line.rstrip("\r\n")==refiner_line]
if len(matches)==2:
    del lines[matches[1]]
    item_path.write_text("".join(lines),encoding="utf-8")
    print("Removed duplicate Refiner item field before adding Calefactor")
elif len(matches)!=1:
    raise RuntimeError("Expected one or two exact Refiner item declarations, found "+str(len(matches)))
edit("common/init/AMItems.java",
    refiner_line+"\n",
    refiner_line+"\n"
    '    RegistryObject<BlockItem> CALEFACTOR = registerBlockItem64(AMBlocks.CALEFACTOR);\n')
edit("common/init/AMItems.java",
    '    RegistryObject<Item> MANA_FOCUS = registerItem64("mana_focus");',
    '    RegistryObject<Item> MANA_FOCUS = registerItem64("mana_focus");\n'
    '    RegistryObject<Item> CHARGE_FOCUS = registerItem64("charge_focus");')
edit("common/init/AMBlockEntities.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlockEntity;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlockEntity;\n'
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlockEntity;')
edit("common/init/AMBlockEntities.java",
    '    RegistryObject<BlockEntityType<EclipseEssenceRefinerBlockEntity>> ESSENCE_REFINER = BLOCK_ENTITY_TYPES.register("essence_refiner", () -> BlockEntityType.Builder.of(EclipseEssenceRefinerBlockEntity::new, AMBlocks.ESSENCE_REFINER.get()).build(null));',
    '    RegistryObject<BlockEntityType<EclipseEssenceRefinerBlockEntity>> ESSENCE_REFINER = BLOCK_ENTITY_TYPES.register("essence_refiner", () -> BlockEntityType.Builder.of(EclipseEssenceRefinerBlockEntity::new, AMBlocks.ESSENCE_REFINER.get()).build(null));\n'
    '    RegistryObject<BlockEntityType<EclipseCalefactorBlockEntity>> CALEFACTOR = BLOCK_ENTITY_TYPES.register("calefactor", () -> BlockEntityType.Builder.of(EclipseCalefactorBlockEntity::new, AMBlocks.CALEFACTOR.get()).build(null));')
edit("common/init/AMMenuTypes.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerMenu;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerMenu;\n'
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorMenu;')
edit("common/init/AMMenuTypes.java",
    '    RegistryObject<MenuType<EclipseEssenceRefinerMenu>> ESSENCE_REFINER = AMRegistries.MENU_TYPES.register("essence_refiner", () -> new MenuType<>(EclipseEssenceRefinerMenu::new,FeatureFlags.DEFAULT_FLAGS));',
    '    RegistryObject<MenuType<EclipseEssenceRefinerMenu>> ESSENCE_REFINER = AMRegistries.MENU_TYPES.register("essence_refiner", () -> new MenuType<>(EclipseEssenceRefinerMenu::new,FeatureFlags.DEFAULT_FLAGS));\n'
    '    RegistryObject<MenuType<EclipseCalefactorMenu>> CALEFACTOR = AMRegistries.MENU_TYPES.register("calefactor", () -> new MenuType<>(EclipseCalefactorMenu::new,FeatureFlags.DEFAULT_FLAGS));')
edit("client/ClientInit.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseEssenceRefinerScreen;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseEssenceRefinerScreen;\n'
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseCalefactorScreen;')
edit("client/ClientInit.java",
    '        MenuScreens.register(AMMenuTypes.ESSENCE_REFINER.get(), EclipseEssenceRefinerScreen::new);',
    '        MenuScreens.register(AMMenuTypes.ESSENCE_REFINER.get(), EclipseEssenceRefinerScreen::new);\n'
    '        MenuScreens.register(AMMenuTypes.CALEFACTOR.get(), EclipseCalefactorScreen::new);')

# Original 1.10.2 AMRecipes formula: "L L" / "SRS" / "SVS"
# L = lapis blue dye meta 4; S=stone, R=redstone, V=Vinteum dust.
recipe=generated/"recipes/calefactor.json"
if recipe.exists():
    previous=json.loads(recipe.read_text(encoding="utf-8"))
    if not isinstance(previous,dict):raise RuntimeError("Invalid existing Calefactor recipe")
    print("Replacing baseline Calefactor recipe with historical grid")
recipe.write_text(json.dumps({"type":"minecraft:crafting_shaped",
 "pattern":["L L","SRS","SVS"],
 "key":{"L":{"item":"minecraft:lapis_lazuli"},
        "S":{"item":"minecraft:stone"},
        "R":{"item":"minecraft:redstone"},
        "V":{"item":"arsmagicalegacy:vinteum_dust"}},
 "result":{"item":"arsmagicalegacy:calefactor"}},indent=2)+"\n")

# Exact original ItemFocusCharge.getRecipeItems(): "CFC", F=Standard Focus,
# C=vanilla GLASS (1.10.2 Blocks.field_150359_w).
focus_recipe=generated/"recipes/charge_focus.json"
if focus_recipe.exists():
    previous=json.loads(focus_recipe.read_text(encoding="utf-8"))
    if not isinstance(previous,dict):raise RuntimeError("Invalid existing Charge Focus recipe")
    print("Replacing baseline Charge Focus recipe with historical grid")
focus_recipe.write_text(json.dumps({"type":"minecraft:crafting_shaped",
    "pattern":["CFC"],
    "key":{"C":{"item":"minecraft:glass"},
           "F":{"item":"arsmagicalegacy:standard_focus"}},
    "result":{"item":"arsmagicalegacy:charge_focus"}},indent=2)+"\n")

# Reuse the refiner's existing oriented/activated block-model architecture;
# the original Calefactor artwork is installed by the v0.99b texture layer.
ref_state=json.loads((assets/"blockstates/essence_refiner.json").read_text())
raw=json.dumps(ref_state).replace("essence_refiner","calefactor")
state=assets/"blockstates/calefactor.json"
if state.exists():
    previous=json.loads(state.read_text(encoding="utf-8"))
    if not isinstance(previous,dict):raise RuntimeError("Invalid existing Calefactor blockstate")
state.write_text(raw+"\n")
for suffix in ("","_active"):
    model=assets/"models/block"/("calefactor"+suffix+".json")
    source=(assets/"models/block"/("essence_refiner"+suffix+".json")).read_text()
    if model.exists():
        previous=json.loads(model.read_text(encoding="utf-8"))
        if not isinstance(previous,dict):raise RuntimeError("Invalid existing Calefactor model")
    model.write_text(source.replace("essence_refiner","calefactor"))
item=assets/"models/item/calefactor.json"
if item.exists():
    previous=json.loads(item.read_text(encoding="utf-8"))
    if not isinstance(previous,dict):raise RuntimeError("Invalid existing Calefactor item model")
item.write_text(json.dumps({"parent":"arsmagicalegacy:block/calefactor"},indent=2)+"\n")
focus=assets/"models/item/charge_focus.json"
if focus.exists():
    previous=json.loads(focus.read_text(encoding="utf-8"))
    if not isinstance(previous,dict):raise RuntimeError("Invalid existing Charge Focus item model")
focus.write_text(json.dumps({"parent":"minecraft:item/generated",
    "textures":{"layer0":"arsmagicalegacy:item/charge_focus"}},indent=2)+"\n")
for locale in ("en_us","de_de"):
    p=assets/"lang"/(locale+".json")
    data=json.loads(p.read_text())
    data["block.arsmagicalegacy.calefactor"]=("Calefactor" if locale=="en_us" else "Calefactor")
    data["container.arsmagicalegacy.calefactor"]=("Calefactor" if locale=="en_us" else "Calefactor")
    data["item.arsmagicalegacy.charge_focus"]=("Charge Focus" if locale=="en_us" else "Ladefokus")
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
# Forge mining + surviving dropped machine
for tag in ("mineable/pickaxe","needs_stone_tool"):
    p=generated/"tags/blocks"/("minecraft_"+tag.replace("/","_")+".json")
    if p.exists():
        obj=json.loads(p.read_text())
        if "arsmagicalegacy:calefactor" not in obj.get("values",[]):
            obj["values"].append("arsmagicalegacy:calefactor")
        p.write_text(json.dumps(obj,indent=2)+"\n")
loot=generated/"loot_tables/blocks/calefactor.json"
if loot.exists():
    previous=json.loads(loot.read_text(encoding="utf-8"))
    if not isinstance(previous,dict):raise RuntimeError("Invalid existing Calefactor loot")
loot.write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
 "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:calefactor"}],
 "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
props=root/"gradle.properties"
s=props.read_text()
if s.count("mod_version=1.5.0-restored.98")!=1:
    raise RuntimeError("CP5 Calefactor requires v0.98 Essence Refiner")
props.write_text(s.replace("mod_version=1.5.0-restored.98",
                           "mod_version=1.5.0-restored.99"))
print("PASS CP5 v0.99: CALefactor block/BE/Menu/Screen, 9 slots, 220 tick / .85 Etherium, speed/mana focus, full NBT, actual furnace recipes, original craft")
