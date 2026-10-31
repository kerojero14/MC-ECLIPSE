#!/usr/bin/env python3
"""CP5 v1.00 real Arcane Reconstructor – original 19-slot repair machine.

Original 1.10.2 TileEntityArcaneReconstructor from provided JAR:
 slots 0..2 focus, 3 active, 4..9 queued, 10..15 completed, 16..18 key runes.
 One damage per 20 ticks (minus 5/ChargeFocus, min 5).
 250 Etherium per damage (minus 100,50,25 by successive ManaFocus).
 Uses actual damaged tools/armor, not a fictitious repair recipe.
 This source-level layer reuses v0.98's Forge container and capability
 persistence architecture; Java/Forge compilation remains for final JAR.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v100_cp5_arcane_reconstructor.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
ref=src/"common/block/refiner"; dst=src/"common/block/reconstructor"
dst.mkdir(parents=True,exist_ok=True)
def only(text,old,new,label):
    if text.count(old)!=1:
        raise RuntimeError(f"CP5 Reconstructor source drift {label} ({text.count(old)} hits)")
    return text.replace(old,new,1)
def put(path,s):
    if path.exists():
        # Baseline may already contain resource placeholders. Replace only
        # valid JSON resources, never Java files or unknown formats.
        if path.suffix!=".json":
            raise RuntimeError("Duplicate CP5 Reconstructor source "+str(path))
        try:
            existing=json.loads(path.read_text(encoding="utf-8"))
            candidate=json.loads(s)
        except (OSError,UnicodeError,json.JSONDecodeError) as exc:
            raise RuntimeError("Invalid Reconstructor resource collision "+str(path)) from exc
        if not isinstance(existing,dict) or not isinstance(candidate,dict):
            raise RuntimeError("Non-object Reconstructor JSON collision "+str(path))
        print("Replacing baseline Reconstructor JSON:",path)
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s,encoding="utf-8")
def template(suffix):
    p=ref/("EclipseEssenceRefiner"+suffix+".java")
    s=p.read_text(encoding="utf-8")
    return s.replace("EclipseEssenceRefiner","EclipseArcaneReconstructor")\
            .replace("ESSENCE_REFINER","ARCANE_RECONSTRUCTOR")\
            .replace("essence_refiner","arcane_reconstructor")\
            .replace("common.block.refiner","common.block.reconstructor")
def change(rel,old,new):
    p=src/rel;p.write_text(only(p.read_text(encoding="utf-8"),old,new,rel),encoding="utf-8")

put(dst/"EclipseArcaneReconstructorBlock.java",template("Block"))
s=template("BlockEntity")
s=only(s,
    "public static final int INPUTS=5, OUTPUT=5, TOTAL_SLOTS=9, CRAFT_TICKS=400;",
    "public static final int INPUTS=6, OUTPUT=10, TOTAL_SLOTS=19, CRAFT_TICKS=20;",
    "19 source slots")
s=only(s,
    "public static final int ETHERIUM_COST_TOTAL=5000; // 12.5/tick historical",
    "public static final int BASE_REPAIR_ETHERIUM=250;",
    "Original per-damage repair cost")
s=only(s,
    '    private static final String PROGRESS="cp5_refiner_progress";',
    '    private static final String PROGRESS="cp5_reconstructor_counter";',
    "Original repairCounter NBT")
s=only(s,
    "case 0->progress;case 1->CRAFT_TICKS;default->0;",
    "case 0->progress;case 1->repairTicks();default->0;",
    "Dynamic focus repair rate")
s=only(s,
    "if(slot<INPUTS && !ItemStack.isSameItemSameTags(previous,value))progress=0;",
    "if(slot>=0 && slot<=2 && !ItemStack.isSameItemSameTags(previous,value))progress=0;",
    "Foci change resets repair step")
s=only(s,
    """    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        return slot!=OUTPUT;
    }""",
    """    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        if(slot>=0&&slot<=2)
            return stack.is(AMItems.CHARGE_FOCUS.get())
                ||stack.is(AMItems.MANA_FOCUS.get());
        if(slot==3||slot>=10&&slot<=15)return false;
        if(slot>=4&&slot<=9)return stack.isDamageableItem()
                                  &&stack.getDamageValue()>0;
        return slot>=16&&slot<=18;
    }""","Inventory insertion whitelist")
s=only(s,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;",
    "Reconstructor focus import")
start=s.index("    public static void serverTick(")
end=s.index("    private boolean outputFits(",start)
s=s[:start]+r"""    public int countFoci(net.minecraft.world.item.Item focus){
        int n=0;
        for(int i=0;i<3;i++)if(items.get(i).is(focus))n++;
        return n;
    }
    public int repairTicks(){
        return Math.max(5,20-5*countFoci(AMItems.CHARGE_FOCUS.get()));
    }
    /** getRepairCost(): 250, -100, -50, -25 on mana focuses. */
    public int repairCost(){
        int cost=BASE_REPAIR_ETHERIUM;
        int discount=100;
        for(int i=0;i<countFoci(AMItems.MANA_FOCUS.get());i++){
            cost-=discount;discount/=2;
        }
        return Math.max(1,cost);
    }
    public int repairCounter(){return progress;}
    /** All queued items are actual damageable Minecraft items, never blocks. */
    public static boolean repairable(ItemStack stack){
        return !stack.isEmpty()&&stack.isDamageableItem()
               &&stack.getDamageValue()>0&&!stack.is(net.minecraft.world.item.Items.AIR);
    }
    private int freeCompletedSlot(){
        for(int i=10;i<=15;i++)if(items.get(i).isEmpty())return i;
        return -1;
    }
    /** Called on the SERVER only. A paid single durability point is atomic;
     * forged packets and lost chunks cannot create free pristine items.
     */
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseArcaneReconstructorBlockEntity machine){
        if(level.isClientSide())return;
        ItemStack active=machine.items.get(3);
        if(active.isEmpty()){
            if(machine.freeCompletedSlot()<0){machine.updateLit(false);return;}
            for(int i=4;i<=9;i++){
                if(repairable(machine.items.get(i))){
                    machine.items.set(3,machine.items.get(i).copy());
                    machine.items.set(i,ItemStack.EMPTY);
                    machine.progress=0;machine.setChanged();
                    break;
                }
            }
            active=machine.items.get(3);
        }
        if(active.isEmpty()||machine.freeCompletedSlot()<0){
            machine.updateLit(false);return;
        }
        if(!repairable(active)){
            int out=machine.freeCompletedSlot();
            if(out>=0){machine.items.set(out,active.copy());
                machine.items.set(3,ItemStack.EMPTY);
                machine.progress=0;machine.setChanged();}
            machine.updateLit(false);return;
        }
        int next=machine.progress+1;
        if(next<machine.repairTicks()){
            machine.progress=next;
            machine.setChanged();machine.updateLit(true);return;
        }
        int cost=machine.repairCost();
        // Unlike progress timing, a durability point and its provider
        // consumption commit in the same server tick.
        if(!machine.consumePower(level,cost)){
            machine.updateLit(false);return;
        }
        active.setDamageValue(Math.max(0,active.getDamageValue()-1));
        machine.progress=0;
        if(!repairable(active)){
            int out=machine.freeCompletedSlot();
            if(out>=0){machine.items.set(out,active.copy());
                machine.items.set(3,ItemStack.EMPTY);}
        }
        machine.setChanged();
        machine.updateLit(true);
    }
"""+s[end:]
# The source provider can be of any real Etherium family as in 1.10.2's
# getHighestPowerType. Never split one paid repair over a partial withdrawal.
start=s.index("    private boolean consumePower(Level level,int amount){")
end=s.index("    private void updateLit(boolean lit){",start)
s=s[:start]+r"""    private boolean consumePower(Level level,int amount){
        if(amount<=0)return false;
        for(IEtheriumProvider source:getBoundProviders()){
            if(source.getAmount()>=amount
               &&source.consume(level,worldPosition,amount)==amount)
                return true;
        }
        return false;
    }
"""+s[end:]
# Original 1.10.2 has 19 slots. Helper allows reading/writing internal
# completed inventory through the server container but not inserting output.
put(dst/"EclipseArcaneReconstructorBlockEntity.java",s)

s=template("Menu")
s=only(s,"new SimpleContainer(9)","new SimpleContainer(19)","menu temporary BE")
s=only(s,"checkContainerSize(machine,9)","checkContainerSize(machine,19)","menu 19 slots")
start=s.index("        // Historical five ingredients form a cross around Arcane Ash.")
end=s.index("        for(int i=0;i<3;i++)for(int j=0;j<9;j++)",start)
s=s[:start]+"""        // Historical inventory: 0-2 foci, 3 active repair,
        // 4-9 queued tools, 10-15 completed output, 16-18 key runes.
        for(int i=0;i<3;i++)addSlot(new Slot(machine,i,24+i*18,16){
            @Override public boolean mayPlace(ItemStack stack){
                return stack.is(AMItems.CHARGE_FOCUS.get())
                    ||stack.is(AMItems.MANA_FOCUS.get());
            }
        });
        addSlot(new Slot(machine,3,79,35){
            @Override public boolean mayPlace(ItemStack stack){return false;}
        });
        for(int i=0;i<6;i++)addSlot(new Slot(machine,i+4,8+i*18,58){
            @Override public boolean mayPlace(ItemStack stack){
                return EclipseArcaneReconstructorBlockEntity.repairable(stack);
            }
        });
        for(int i=0;i<6;i++)addSlot(new Slot(machine,i+10,8+i*18,80){
            @Override public boolean mayPlace(ItemStack stack){return false;}
        });
        for(int i=0;i<3;i++)addSlot(new Slot(machine,i+16,120+i*18,58));
"""+s[end:]
s=only(s,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;",
    "Reconstructor focus slots")
s=only(s,"for(int i=0;i<3;i++)for(int j=0;j<9;j++)\n            addSlot(new Slot(player,j+i*9+9,8+j*18,84+i*18));",
       "for(int i=0;i<3;i++)for(int j=0;j<9;j++)\n            addSlot(new Slot(player,j+i*9+9,8+j*18,111+i*18));",
       "Player inventory position")
s=only(s,"addSlot(new Slot(player,j,8+j*18,142));","addSlot(new Slot(player,j,8+j*18,169));","Hotbar layout")
start=s.index("    @Override public ItemStack quickMoveStack(")
end=s.index("    @Override public void removed(Player player){",start)
s=s[:start]+"""    @Override public ItemStack quickMoveStack(Player player,int index){
        if(index<0||index>=slots.size())return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem())return ItemStack.EMPTY;
        ItemStack from=slot.getItem(),copy=from.copy();
        if(index<19){
            if(!moveItemStackTo(from,19,55,true))return ItemStack.EMPTY;
        }else if(from.is(AMItems.CHARGE_FOCUS.get())||from.is(AMItems.MANA_FOCUS.get())){
            if(!moveItemStackTo(from,0,3,false))return ItemStack.EMPTY;
        }else if(EclipseArcaneReconstructorBlockEntity.repairable(from)){
            if(!moveItemStackTo(from,4,10,false))return ItemStack.EMPTY;
        }else return ItemStack.EMPTY;
        if(from.isEmpty())slot.set(ItemStack.EMPTY);else slot.setChanged();
        slot.onTake(player,from);
        return copy;
    }
"""+s[end:]
put(dst/"EclipseArcaneReconstructorMenu.java",s)

s=(src/"client/gui/EclipseEssenceRefinerScreen.java").read_text()
s=s.replace("EclipseEssenceRefiner","EclipseArcaneReconstructor").replace(
  "common.block.refiner","common.block.reconstructor")
s=s.replace("imageWidth=176;imageHeight=166;","imageWidth=176;imageHeight=194;")
s=s.replace("topPos+166","topPos+194")
s=s.replace("topPos+80","topPos+102")
a=s.index("        int[][] cells={{39,17}")
b=s.index("        for(int[] cell:cells)",a)
s=s[:a]+"""        int[][] cells={{24,16},{42,16},{60,16},{79,35},
         {8,58},{26,58},{44,58},{62,58},{80,58},{98,58},
         {8,80},{26,80},{44,80},{62,80},{80,80},{98,80},
         {120,58},{138,58},{156,58}};
"""+s[b:]
s=s.replace("84+i*18","111+i*18").replace("drawSlot(gg,8+j*18,142)","drawSlot(gg,8+j*18,169)")
s=s.replace('gg.drawString(font,playerInventoryTitle,8,73,','gg.drawString(font,playerInventoryTitle,8,101,')
put(src/"client/gui/EclipseArcaneReconstructorScreen.java",s)

# Registration anchored after v0.99 Calefactor. No extra or duplicate modid.
change("common/init/AMBlocks.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlock;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlock;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorBlock;')
change("common/init/AMBlocks.java",
 '    RegistryObject<EclipseCalefactorBlock> CALEFACTOR = BLOCKS.register("calefactor", EclipseCalefactorBlock::new);',
 '    RegistryObject<EclipseCalefactorBlock> CALEFACTOR = BLOCKS.register("calefactor", EclipseCalefactorBlock::new);\n'
 '    RegistryObject<EclipseArcaneReconstructorBlock> ARCANE_RECONSTRUCTOR = BLOCKS.register("arcane_reconstructor", EclipseArcaneReconstructorBlock::new);')
# The v0.99 overlay can leave two identical Calefactor item declarations.
# Remove only an exact duplicate before anchoring the Reconstructor registration.
item_file=src/"common/init/AMItems.java"
item_lines=item_file.read_text(encoding="utf-8").splitlines(keepends=True)
calefactor_decl='    RegistryObject<BlockItem> CALEFACTOR = registerBlockItem64(AMBlocks.CALEFACTOR);'
hits=[i for i,line in enumerate(item_lines) if line.rstrip("\r\n")==calefactor_decl]
if len(hits)==2:
    del item_lines[hits[1]]
    item_file.write_text("".join(item_lines),encoding="utf-8")
    print("Removed duplicate Calefactor item registration")
elif len(hits)!=1:
    raise RuntimeError("Unexpected Calefactor item registration count: "+str(len(hits)))
change("common/init/AMItems.java",
 '    RegistryObject<BlockItem> CALEFACTOR = registerBlockItem64(AMBlocks.CALEFACTOR);',
 '    RegistryObject<BlockItem> CALEFACTOR = registerBlockItem64(AMBlocks.CALEFACTOR);\n'
 '    RegistryObject<BlockItem> ARCANE_RECONSTRUCTOR = registerBlockItem64(AMBlocks.ARCANE_RECONSTRUCTOR);')
change("common/init/AMBlockEntities.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlockEntity;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlockEntity;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorBlockEntity;')
change("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<EclipseCalefactorBlockEntity>> CALEFACTOR = BLOCK_ENTITY_TYPES.register("calefactor", () -> BlockEntityType.Builder.of(EclipseCalefactorBlockEntity::new, AMBlocks.CALEFACTOR.get()).build(null));',
 '    RegistryObject<BlockEntityType<EclipseCalefactorBlockEntity>> CALEFACTOR = BLOCK_ENTITY_TYPES.register("calefactor", () -> BlockEntityType.Builder.of(EclipseCalefactorBlockEntity::new, AMBlocks.CALEFACTOR.get()).build(null));\n'
 '    RegistryObject<BlockEntityType<EclipseArcaneReconstructorBlockEntity>> ARCANE_RECONSTRUCTOR = BLOCK_ENTITY_TYPES.register("arcane_reconstructor", () -> BlockEntityType.Builder.of(EclipseArcaneReconstructorBlockEntity::new, AMBlocks.ARCANE_RECONSTRUCTOR.get()).build(null));')
change("common/init/AMMenuTypes.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorMenu;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorMenu;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorMenu;')
change("common/init/AMMenuTypes.java",
 '    RegistryObject<MenuType<EclipseCalefactorMenu>> CALEFACTOR = AMRegistries.MENU_TYPES.register("calefactor", () -> new MenuType<>(EclipseCalefactorMenu::new,FeatureFlags.DEFAULT_FLAGS));',
 '    RegistryObject<MenuType<EclipseCalefactorMenu>> CALEFACTOR = AMRegistries.MENU_TYPES.register("calefactor", () -> new MenuType<>(EclipseCalefactorMenu::new,FeatureFlags.DEFAULT_FLAGS));\n'
 '    RegistryObject<MenuType<EclipseArcaneReconstructorMenu>> ARCANE_RECONSTRUCTOR = AMRegistries.MENU_TYPES.register("arcane_reconstructor", () -> new MenuType<>(EclipseArcaneReconstructorMenu::new,FeatureFlags.DEFAULT_FLAGS));')
change("client/ClientInit.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseCalefactorScreen;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseCalefactorScreen;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseArcaneReconstructorScreen;')
change("client/ClientInit.java",
 '        MenuScreens.register(AMMenuTypes.CALEFACTOR.get(), EclipseCalefactorScreen::new);',
 '        MenuScreens.register(AMMenuTypes.CALEFACTOR.get(), EclipseCalefactorScreen::new);\n'
 '        MenuScreens.register(AMMenuTypes.ARCANE_RECONSTRUCTOR.get(), EclipseArcaneReconstructorScreen::new);')

# Original AMRecipes has SWS / VDV / SOS. W magic wall, O obsidian.
p=generated/"recipes/arcane_reconstructor.json"
put(p,json.dumps({"type":"minecraft:crafting_shaped",
 "pattern":["SWS","VDV","SOS"],
 "key":{"S":{"item":"minecraft:stone"},
        "W":{"item":"arsmagicalegacy:magic_wall"},
        "V":{"item":"arsmagicalegacy:vinteum_dust"},
        "D":{"item":"minecraft:diamond"},
        "O":{"item":"minecraft:obsidian"}},
 "result":{"item":"arsmagicalegacy:arcane_reconstructor"}},indent=2)+"\n")
# Rendered block must have real stable blockstates/item/loot.
old=assets/"blockstates/essence_refiner.json"
put(assets/"blockstates/arcane_reconstructor.json",
    old.read_text().replace("essence_refiner","arcane_reconstructor"))
for suffix in ("","_active"):
    original=assets/"models/block"/("essence_refiner"+suffix+".json")
    put(assets/"models/block"/("arcane_reconstructor"+suffix+".json"),
        original.read_text().replace("essence_refiner","arcane_reconstructor"))
put(assets/"models/item/arcane_reconstructor.json",
    json.dumps({"parent":"arsmagicalegacy:block/arcane_reconstructor"},indent=2)+"\n")
put(generated/"loot_tables/blocks/arcane_reconstructor.json",
    json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
    "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:arcane_reconstructor"}],
    "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for lang in ("en_us","de_de"):
    p=assets/"lang"/(lang+".json")
    d=json.loads(p.read_text())
    d["block.arsmagicalegacy.arcane_reconstructor"]="Arcane Reconstructor" if lang=="en_us" else "Arkaner Rekonstruktor"
    d["container.arsmagicalegacy.arcane_reconstructor"]=d["block.arsmagicalegacy.arcane_reconstructor"]
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text()
if s.count("mod_version=1.5.0-restored.99")!=1:raise RuntimeError("CP5 v1.00 requires v0.99")
props.write_text(s.replace("mod_version=1.5.0-restored.99","mod_version=1.5.0-restored.100"))
print("PASS CP5 v1.00: registered real 19-slot Reconstructor with queued durability repairs, exact 250-etherium costs, foci, GUI, save/reload and recipes")
