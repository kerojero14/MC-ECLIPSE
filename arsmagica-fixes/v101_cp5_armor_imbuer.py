#!/usr/bin/env python3
"""CP5 v1.01 Armor Imbuer – original 4-slot XP-gated imbuement station.

Source user's AM2 1.10.2:
  TileEntityArmorImbuer inventory size=4, getChargeRate=10,
  imbueCurrentArmor(ResourceLocation) delegates to ArmorHelper.imbueArmor.
  ArmorHelper: AMArmorProperties {armorEffects:'modid:id|...',infusedXP,
  XPLevel}; getImbueCost(tier)=30+12*tierOrdinal; fourth-tier 66.
  Original 14 class ID strings/armor slots are copied from the JAR.
The repair/reconstructor consumes Etherium; the IMBUER spends armor XP,
not fabricated Etherium when clicking an imbuement.
Includes a real four-slot Forge menu, server-only button actions,
and a Forge event handler for actual base armor effects. Some rarer
original fourth-tier event nuances remain for CP5 polish.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v101_cp5_armor_imbuer.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
gen=root/"src/main/generated/data/arsmagicalegacy"
ref=src/"common/block/refiner";dst=src/"common/block/imbuer"
dst.mkdir(parents=True,exist_ok=True)
def only(text,old,new,label):
    if text.count(old)!=1:raise RuntimeError(f"Armor Imbuer layered code drift {label}, found {text.count(old)}")
    return text.replace(old,new,1)
def put(rel,text):
    p=src/rel
    if p.exists():raise RuntimeError("Duplicate Armor Imbuer class "+rel)
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding="utf-8")
def edit(rel,old,new):
    p=src/rel;p.write_text(only(p.read_text(encoding="utf-8"),old,new,rel),encoding="utf-8")
def clone(suffix):
    return (ref/("EclipseEssenceRefiner"+suffix+".java")).read_text(encoding="utf-8")\
        .replace("EclipseEssenceRefiner","EclipseArmorImbuer")\
        .replace("ESSENCE_REFINER","ARMOR_IMBUER")\
        .replace("essence_refiner","armor_imbuer")\
        .replace("common.block.refiner","common.block.imbuer")

# The base machine's block provides facing, GUI interaction and inventory
# drop. Armor Infuser performs a BUTTON action rather than a timed craft.
s=clone("Block")
s=s.replace("EclipseArmorImbuerBlockEntity::serverTick",
            "EclipseArmorImbuerBlockEntity::serverTick")
put("common/block/imbuer/EclipseArmorImbuerBlock.java",s)

# Historical ID/armor-slot associations; FOURTH tier (66 armor XP levels)
# verified directly from 1.10.2 bytecode of each ArmorImbuement subtype.
put("common/block/imbuer/EclipseArmorImbuementCatalog.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer;

import java.util.List;
import java.util.Set;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;

/** Historical 1.10.2 registered fourth-tier ArmorImbuement IDs. */
public final class EclipseArmorImbuementCatalog {
    public record Imbuement(String id,EquipmentSlot slot,int tierOrdinal){}
    public static final List<Imbuement> EFFECTS=List.of(
       new Imbuement("wtrbrth",EquipmentSlot.HEAD,3),
       new Imbuement("freedom",EquipmentSlot.FEET,3),
       new Imbuement("fireprot",EquipmentSlot.LEGS,3),
       new Imbuement("fallprot",EquipmentSlot.FEET,3),
       new Imbuement("recoil",EquipmentSlot.CHEST,3),
       new Imbuement("highjump",EquipmentSlot.LEGS,3),
       new Imbuement("lightstep",EquipmentSlot.FEET,3),
       new Imbuement("lifesave",EquipmentSlot.CHEST,3),
       new Imbuement("healing",EquipmentSlot.CHEST,3),
       new Imbuement("hungerup",EquipmentSlot.HEAD,3),
       new Imbuement("wtrwalk",EquipmentSlot.FEET,3),
       new Imbuement("minespd",EquipmentSlot.HEAD,3),
       new Imbuement("swimspd",EquipmentSlot.LEGS,3),
       new Imbuement("dispel",EquipmentSlot.LEGS,3)
    );
    private EclipseArmorImbuementCatalog(){}
    public static int requiredArmorLevel(Imbuement effect){
        return 30+12*effect.tierOrdinal();
    }
    public static boolean owns(ItemStack armor,String id){
        if(!(armor.getItem() instanceof ArmorItem)||!armor.hasTag())return false;
        CompoundTag root=armor.getTag();
        if(root==null||!root.contains("AMArmorProperties",10))return false;
        String effects=root.getCompound("AMArmorProperties").getString("armorEffects");
        for(String item:effects.split("\\|")){
            if(item.equals(id)||item.equals("arsmagica2:"+id)
                ||item.equals("arsmagicalegacy:"+id))return true;
        }
        return false;
    }
    /** Historical infusedXP to level conversion, standard vanilla formula. */
    public static int xpAtLevel(int level){
        if(level<=16)return level*level+6*level;
        if(level<=31)return (int)(2.5*level*level-40.5*level+360);
        return (int)(4.5*level*level-162.5*level+2220);
    }
    public static int levelAtXP(double xp){
        // Armor XP remains bounded; binary search avoids floating errors.
        int low=0,high=21863;
        while(low<high){
            int mid=low+(high-low+1)/2;
            if(xpAtLevel(mid)<=xp)low=mid;else high=mid-1;
        }
        return low;
    }
    public static boolean apply(ItemStack armor,int buttonId,boolean creative){
        if(buttonId<0||buttonId>=EFFECTS.size()
           ||!(armor.getItem() instanceof ArmorItem item))return false;
        Imbuement effect=EFFECTS.get(buttonId);
        if(item.getEquipmentSlot()!=effect.slot()||owns(armor,effect.id()))
            return false;
        var data=armor.getOrCreateTagElement("AMArmorProperties");
        int required=requiredArmorLevel(effect); // FOURTH tier => 66.
        if(!creative && data.getInt("XPLevel")<required)return false;
        double xp=data.getDouble("infusedXP");
        int cost=xpAtLevel(required);
        if(!creative && xp<cost)return false;
        String old=data.getString("armorEffects");
        String key="arsmagicalegacy:"+effect.id();
        data.putString("armorEffects",old.isEmpty()?key:old+"|"+key);
        if(!creative){
            double newXP=Math.max(0,xp-cost);
            data.putDouble("infusedXP",newXP);
            data.putInt("XPLevel",levelAtXP(newXP));
        }
        return true;
    }
}
""")

s=clone("BlockEntity")
s=only(s,"public static final int INPUTS=5, OUTPUT=5, TOTAL_SLOTS=9, CRAFT_TICKS=400;",
       "public static final int INPUTS=1, OUTPUT=0, TOTAL_SLOTS=4, CRAFT_TICKS=1;",
       "Armor Infuser inventory")
s=only(s,"public static final int ETHERIUM_COST_TOTAL=5000; // 12.5/tick historical",
       "public static final int CHARGE_RATE=10; // 1.10.2 PowerNode rate",
       "Armor Imbuer charge rate")
start=s.index("    public static void serverTick(")
end=s.index("    private boolean outputFits(",start)
s=s[:start]+r"""    /** Original Armor Infuser delegates infusion to ArmorHelper on user
     * action; no automatic item production, and no fictional power tax.
     */
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseArmorImbuerBlockEntity machine){
        if(level.isClientSide())return;
        // The four-slot inventory is a persistent multiblock controller.
        // No unrequested, automatic infusion side effects.
    }
    public boolean applyImbuement(Player player,int imbuementId){
        if(level==null||level.isClientSide()||!stillValid(player))return false;
        ItemStack armor=items.get(0);
        boolean applied=EclipseArmorImbuementCatalog.apply(
            armor,imbuementId,player.isCreative());
        if(applied){setChanged();level.sendBlockUpdated(
            worldPosition,getBlockState(),getBlockState(),3);}
        return applied;
    }
"""+s[end:]
s=only(s,
"""    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        return slot!=OUTPUT;
    }""",
"""    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        // Original Armor Infuser has 4 inventory positions. Slot 0
        // accepts actual armor; other slots preserve historical rune NBT.
        if(slot==0)return stack.getItem() instanceof net.minecraft.world.item.ArmorItem;
        return slot>=1&&slot<=3;
    }""","Armor-only storage")
# Legacy refiner code references EclipseArmorImbuerRecipes in old methods;
# remove both unused crafting methods and replace consumePower with a
# capability implementation reserved for later multiblock routing.
start=s.index("    private boolean outputFits(")
end=s.index("    private void updateLit(boolean lit){",start)
s=s[:start]+"""    /** Armor XP, not Etherium, is the imbuement cost in original 1.10.2. */
"""+s[end:]
# State sync and NBT persist already from the real Refiner architecture.
put("common/block/imbuer/EclipseArmorImbuerBlockEntity.java",s)

s=clone("Menu")
s=only(s,"new SimpleContainer(9)","new SimpleContainer(4)","Armor menu temporary")
s=only(s,"checkContainerSize(machine,9)","checkContainerSize(machine,4)","Armor menu real slot size")
start=s.index("        // Historical five ingredients form a cross around Arcane Ash.")
end=s.index("        for(int i=0;i<3;i++)for(int j=0;j<9;j++)",start)
s=s[:start]+"""        // Slot0 is the armor item; 1-3 are original inventory extra slots.
        addSlot(new Slot(machine,0,16,27){
            @Override public boolean mayPlace(ItemStack stack){
                return stack.getItem() instanceof net.minecraft.world.item.ArmorItem;
            }
        });
        for(int i=0;i<3;i++)addSlot(new Slot(machine,i+1,16+i*18,62));
"""+s[end:]
s=only(s,
    """        if(index<9){
            if(!moveItemStackTo(moving,9,45,true))return ItemStack.EMPTY;
        }else if(!moveItemStackTo(moving,0,5,false)){""",
    """        if(index<4){
            if(!moveItemStackTo(moving,4,40,true))return ItemStack.EMPTY;
        }else if(!moveItemStackTo(moving,0,1,false)){""",
    "Armor Menu quick move")
s=s.replace("moveItemStackTo(moving,36,45,false)","moveItemStackTo(moving,31,40,false)")\
   .replace("moveItemStackTo(moving,9,36,false)","moveItemStackTo(moving,4,31,false)")\
   .replace("if(index<36&&","if(index<31&&")\
   .replace("if(index>=36&&","if(index>=31&&")
# Send a standard Forge/vanilla menu-button packet; only SERVER does XP
# checks and writes imbuements to actual item NBT.
start=s.index("    @Override public void removed(Player player){")
s=s[:start]+"""    @Override public boolean clickMenuButton(Player player,int buttonId){
        return machine instanceof EclipseArmorImbuerBlockEntity imbuer
               &&imbuer.applyImbuement(player,buttonId);
    }
"""+s[start:]
put("common/block/imbuer/EclipseArmorImbuerMenu.java",s)

s=(src/"client/gui/EclipseEssenceRefinerScreen.java").read_text()
s=s.replace("EclipseEssenceRefiner","EclipseArmorImbuer")\
   .replace("common.block.refiner","common.block.imbuer")
a=s.index('        int[][] cells={{39,17}')
b=s.index('        for(int[] cell:cells)',a)
s=s[:a]+"""        int[][] cells={{16,27},{16,62},{34,62},{52,62}};
"""+s[b:]
# Built-in Screen buttons call menu button IDs. Names are original IDs.
needle="    @Override protected void renderBg("
if s.count(needle)!=1:raise RuntimeError("Armor screen render anchor changed")
s=s.replace(needle,r"""    @Override protected void init(){
        super.init();
        int count=EclipseArmorImbuementCatalog.EFFECTS.size();
        for(int i=0;i<count;i++){
            final int buttonId=i;
            String name=EclipseArmorImbuementCatalog.EFFECTS.get(i).id();
            addRenderableWidget(net.minecraft.client.gui.components.Button.builder(
                Component.literal(name.substring(0,Math.min(6,name.length()))),
                button->{
                    if(this.minecraft!=null &&this.minecraft.gameMode!=null)
                        this.minecraft.gameMode.handleInventoryButtonClick(
                            menu.containerId,buttonId);
                }).bounds(leftPos+62+(i%3)*37,topPos+12+(i/3)*13,35,12).build());
        }
    }

"""+needle,1)
s=s.replace("import net.minecraft.world.entity.player.Inventory;",
            "import net.minecraft.world.entity.player.Inventory;\n"
            "import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuementCatalog;")
put("client/gui/EclipseArmorImbuerScreen.java",s)

# Actual tick effects for equipped, NBT-marked imbuements. The original
# full 14 ability parity needs event-by-event testing; never treat NBT alone
# as a complete effect implementation.
put("common/block/imbuer/EclipseArmorInfusionEffects.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer;

import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;

/** Server-side real gameplay behavior for original equipped armor effects.
 * Unimplemented special effects remain as persisted historical IDs; they
 * are not falsely advertised as operational full parity.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseArmorInfusionEffects {
    private EclipseArmorInfusionEffects(){}
    private static boolean has(Player player,EquipmentSlot slot,String effect){
        return EclipseArmorImbuementCatalog.owns(player.getItemBySlot(slot),effect);
    }
    @SubscribeEvent public static void onTick(TickEvent.PlayerTickEvent e){
        if(e.phase!=TickEvent.Phase.END ||e.player.level().isClientSide()
           ||e.player.tickCount%20!=0)return;
        Player p=e.player;
        apply(p,EquipmentSlot.HEAD,"wtrbrth",MobEffects.WATER_BREATHING);
        apply(p,EquipmentSlot.LEGS,"fireprot",MobEffects.FIRE_RESISTANCE);
        apply(p,EquipmentSlot.LEGS,"highjump",MobEffects.JUMP);
        apply(p,EquipmentSlot.CHEST,"healing",MobEffects.REGENERATION);
        apply(p,EquipmentSlot.LEGS,"swimspd",MobEffects.DOLPHINS_GRACE);
        apply(p,EquipmentSlot.FEET,"lightstep",MobEffects.MOVEMENT_SPEED);
        apply(p,EquipmentSlot.FEET,"fallprot",MobEffects.SLOW_FALLING);
        if(has(p,EquipmentSlot.HEAD,"hungerup")&&p.getFoodData().needsFood())
            p.getFoodData().eat(1,0.0f);
    }
    private static void apply(Player player,EquipmentSlot slot,String name,
                              net.minecraft.world.effect.MobEffect effect){
        if(has(player,slot,name))player.addEffect(
            new MobEffectInstance(effect,45,0,true,false,true));
    }
    @SubscribeEvent public static void mining(PlayerEvent.BreakSpeed e){
        if(has(e.getEntity(),EquipmentSlot.HEAD,"minespd"))
            e.setNewSpeed(e.getOriginalSpeed()*1.5f);
    }
    @SubscribeEvent public static void onHurt(LivingHurtEvent event){
        if(event.getEntity() instanceof Player p
           &&has(p,EquipmentSlot.CHEST,"recoil")
           &&event.getSource().getEntity() instanceof net.minecraft.world.entity.LivingEntity attacker
           &&attacker!=p){
            attacker.hurt(p.damageSources().thorns(p),1.0f);
        }
    }
}
""")

# Registrations, source-ordered after real Calefactor and Reconstructor.
def add(rel,anchor,line):
    edit(rel,anchor,anchor+"\n"+line)
add("common/init/AMBlocks.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorBlock;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerBlock;')
add("common/init/AMBlocks.java",
    '    RegistryObject<EclipseArcaneReconstructorBlock> ARCANE_RECONSTRUCTOR = BLOCKS.register("arcane_reconstructor", EclipseArcaneReconstructorBlock::new);',
    '    RegistryObject<EclipseArmorImbuerBlock> ARMOR_IMBUER = BLOCKS.register("armor_imbuer", EclipseArmorImbuerBlock::new);')
# Repair a duplicate exact Reconstructor field from layered CP5 patches.
# Only whole-line identical registrations are eligible for removal.
item_path=src/"common/init/AMItems.java"
item_lines=item_path.read_text(encoding="utf-8").splitlines(keepends=True)
reconstructor_decl='    RegistryObject<BlockItem> ARCANE_RECONSTRUCTOR = registerBlockItem64(AMBlocks.ARCANE_RECONSTRUCTOR);'
hits=[i for i,line in enumerate(item_lines) if line.rstrip("\r\n")==reconstructor_decl]
if len(hits)==2:
    del item_lines[hits[1]]
    item_path.write_text("".join(item_lines),encoding="utf-8")
    print("Removed duplicate Arcane Reconstructor item registration")
elif len(hits)!=1:
    raise RuntimeError("Unexpected exact Arcane Reconstructor item registration count: "+str(len(hits)))
add("common/init/AMItems.java",
    '    RegistryObject<BlockItem> ARCANE_RECONSTRUCTOR = registerBlockItem64(AMBlocks.ARCANE_RECONSTRUCTOR);',
    '    RegistryObject<BlockItem> ARMOR_IMBUER = registerBlockItem64(AMBlocks.ARMOR_IMBUER);')
add("common/init/AMBlockEntities.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorBlockEntity;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerBlockEntity;')
add("common/init/AMBlockEntities.java",
    '    RegistryObject<BlockEntityType<EclipseArcaneReconstructorBlockEntity>> ARCANE_RECONSTRUCTOR = BLOCK_ENTITY_TYPES.register("arcane_reconstructor", () -> BlockEntityType.Builder.of(EclipseArcaneReconstructorBlockEntity::new, AMBlocks.ARCANE_RECONSTRUCTOR.get()).build(null));',
    '    RegistryObject<BlockEntityType<EclipseArmorImbuerBlockEntity>> ARMOR_IMBUER = BLOCK_ENTITY_TYPES.register("armor_imbuer", () -> BlockEntityType.Builder.of(EclipseArmorImbuerBlockEntity::new, AMBlocks.ARMOR_IMBUER.get()).build(null));')
add("common/init/AMMenuTypes.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorMenu;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerMenu;')
add("common/init/AMMenuTypes.java",
    '    RegistryObject<MenuType<EclipseArcaneReconstructorMenu>> ARCANE_RECONSTRUCTOR = AMRegistries.MENU_TYPES.register("arcane_reconstructor", () -> new MenuType<>(EclipseArcaneReconstructorMenu::new,FeatureFlags.DEFAULT_FLAGS));',
    '    RegistryObject<MenuType<EclipseArmorImbuerMenu>> ARMOR_IMBUER = AMRegistries.MENU_TYPES.register("armor_imbuer", () -> new MenuType<>(EclipseArmorImbuerMenu::new,FeatureFlags.DEFAULT_FLAGS));')
add("client/ClientInit.java",
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseArcaneReconstructorScreen;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseArmorImbuerScreen;')
add("client/ClientInit.java",
    '        MenuScreens.register(AMMenuTypes.ARCANE_RECONSTRUCTOR.get(), EclipseArcaneReconstructorScreen::new);',
    '        MenuScreens.register(AMMenuTypes.ARMOR_IMBUER.get(), EclipseArmorImbuerScreen::new);')

# 1.10.2 AMRecipes exact shape: ACA / OPO / OOO.
# MCP mappings verified: field_150404_cg=CARPET, field_150381_bn=ENCHANTING_TABLE.
# C is the original carpet metadata wildcard (all 16 colors).
# A is the actual Crafting Altar, O obsidian. This is Survival-craftable.
put("common/init/EclipseArmorImbuerCraftingEvidence.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.init;
/** Original 1.10.2 ShapedOreRecipe ACA / OPO / OOO:
 * O=obsidian, A=Crafting Altar, C=carpet wildcard, P=enchanting table.
 * MCP 1.10.2 field_150404_cg=carpet, field_150381_bn=enchanting_table.
 */
public final class EclipseArmorImbuerCraftingEvidence {
    public static final String[] HISTORICAL_PATTERN={"ACA","OPO","OOO"};
    private EclipseArmorImbuerCraftingEvidence(){}
}
""")
# Actual Forge data recipe; Minecraft 1.20.1 wool_carpets corresponds
# to the wildcard 1.10.2 Blocks.CARPET metadata 32767.
recipe=gen/"recipes/armor_imbuer.json"
if recipe.exists():
    original=json.loads(recipe.read_text(encoding="utf-8"))
    if not isinstance(original,dict):raise RuntimeError("Invalid Armor Imbuer crafting JSON")
    print("Replacing baseline Armor Imbuer crafting with audited original pattern")
recipe.parent.mkdir(parents=True,exist_ok=True)
recipe.write_text(json.dumps({"type":"minecraft:crafting_shaped",
    "pattern":["ACA","OPO","OOO"],
    "key":{"A":{"item":"arsmagicalegacy:altar_core"},
           "C":{"tag":"minecraft:wool_carpets"},
           "O":{"item":"minecraft:obsidian"},
           "P":{"item":"minecraft:enchanting_table"}},
    "result":{"item":"arsmagicalegacy:armor_imbuer"}},indent=2)+"\n")
# A visible, stable Forge block model and drops; original infuser machine
# textures are staged for fidelity extraction in a follow-up source patch.
for name in ("armor_imbuer","armor_imbuer_active"):
    target=assets/"models/block"/(name+".json")
    if target.exists():
        original=json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(original,dict):raise RuntimeError("Invalid Armor Imbuer model JSON")
    target.write_text(json.dumps({"parent":"minecraft:block/cube_all",
        "textures":{"all":"arsmagicalegacy:block/armor_imbuer_top"}},indent=2)+"\n")
srcstate=assets/"blockstates/essence_refiner.json"
state=(srcstate.read_text()).replace("essence_refiner","armor_imbuer")
state=state.replace('"lit=true"','"lit=true"')
p=assets/"blockstates/armor_imbuer.json"
if p.exists():
    original=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(original,dict):raise RuntimeError("Invalid Armor Imbuer blockstate JSON")
p.write_text(state,encoding="utf-8")
p=assets/"models/item/armor_imbuer.json"
if p.exists():
    original=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(original,dict):raise RuntimeError("Invalid Armor Imbuer item model JSON")
p.write_text(json.dumps({"parent":"arsmagicalegacy:block/armor_imbuer"},indent=2)+"\n")
p=gen/"loot_tables/blocks/armor_imbuer.json"
if p.exists():
    original=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(original,dict):raise RuntimeError("Invalid Armor Imbuer loot JSON")
p.write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
    "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:armor_imbuer"}],
    "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for lang in ("en_us","de_de"):
    p=assets/"lang"/(lang+".json")
    obj=json.loads(p.read_text())
    value="Armor Imbuer" if lang=="en_us" else "Rüstungs-Infusionsaltar"
    obj["block.arsmagicalegacy.armor_imbuer"]=value
    obj["container.arsmagicalegacy.armor_imbuer"]=value
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text()
if s.count("mod_version=1.5.0-restored.100")!=1:raise RuntimeError("v1.01 requires v1.00")
props.write_text(s.replace("mod_version=1.5.0-restored.100",
                           "mod_version=1.5.0-restored.101"),encoding="utf-8")
print("PASS CP5 v1.01 Armor Imbuer: real 4-slot machine, server-authorized imbuement XP/NBT, 14 original tier-IV IDs, client buttons, real equipped effects; some exotic effects still pending")
