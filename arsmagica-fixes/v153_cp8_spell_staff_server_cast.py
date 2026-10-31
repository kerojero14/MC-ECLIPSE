#!/usr/bin/env python3
"""CP8 v1.53 – server-authoritative spell-bound rechargeable/castable staff.

Port of historical ItemSpellStaff behaviors: actual serialized spell stack
in staff NBT, persistent charge, NBT name, charge charged ONLY for successful
casts; binding from real offhand Spell item. For now instantaneous spells
only; charge maxima and graphic are TEMPORARY until 1.10.2 staff audit.
Dedicated staff item IDs are port additions, not historical ID claims.
No CI, Forge compilation or Survival tests executed.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v153_cp8_spell_staff_server_cast.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/item/EclipseSpellStaffItem.java"
if p.exists():raise RuntimeError("CP8 staff already exists")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** AM2 staff mechanics: embedded valid Spell, persistent charge,
 * real spell cast (not a mock effect), server-only charge accounting.
 * Initial capacity is a port placeholder until original staff NBT audit.
 */
public final class EclipseSpellStaffItem extends Item {
    private static final String SPELL_KEY="cp8_staff_spell";
    private static final String CHARGE_KEY="cp8_staff_charge";
    private static final String NAME_KEY="cp8_staff_spell_name";
    private final int capacity;

    public EclipseSpellStaffItem(int capacity){
        super(new Item.Properties().stacksTo(1));
        if(capacity<=0)throw new IllegalArgumentException("Bad staff charge capacity");
        this.capacity=capacity;
    }
    public int maxCharge(){return capacity;}

    public ItemStack storedSpell(ItemStack staff){
        if(!staff.hasTag() || !staff.getTag().contains(SPELL_KEY,Tag.TAG_COMPOUND))
            return ItemStack.EMPTY;
        try {
            ItemStack spell=ItemStack.of(staff.getTag().getCompound(SPELL_KEY));
            if(!spell.is(AMItems.SPELL.get()) || spell.getCount()!=1)
                return ItemStack.EMPTY;
            return ArsMagicaAPI.get().getSpellHelper().getSpell(spell).isValid()
                ? spell : ItemStack.EMPTY;
        }catch(RuntimeException ex){
            return ItemStack.EMPTY;
        }
    }
    public float charge(ItemStack staff){
        if(!staff.hasTag())return capacity;
        var nbt=staff.getTag();
        if(!nbt.contains(CHARGE_KEY,Tag.TAG_FLOAT))return capacity;
        float value=nbt.getFloat(CHARGE_KEY);
        return Float.isFinite(value)?Math.max(0,Math.min(capacity,value)):0;
    }
    /** Retains charge on spell changes, does not consume the player's Spell.
     * Caller MUST hold a validated real Spell item. */
    public boolean bind(ItemStack staff,ItemStack spell){
        if(!spell.is(AMItems.SPELL.get()) || spell.getCount()!=1)return false;
        var helper=ArsMagicaAPI.get().getSpellHelper();
        if(!helper.getSpell(spell).isValid())return false;
        float old=charge(staff);
        CompoundTag tag=staff.getOrCreateTag();
        tag.put(SPELL_KEY,spell.copy().save(new CompoundTag()));
        tag.putFloat(CHARGE_KEY,old);
        tag.putString(NAME_KEY,spell.getHoverName().getString());
        return true;
    }

    @Override public InteractionResultHolder<ItemStack> use(
            Level level,Player player,InteractionHand hand){
        ItemStack held=player.getItemInHand(hand);
        if(!ArsMagicaAPI.get().getMagicHelper().knowsMagic(player))
            return InteractionResultHolder.fail(held);
        if(level.isClientSide)
            return InteractionResultHolder.sidedSuccess(held,true);
        // Original setSpellScroll stores a COPY of an actual SpellItem.
        // On the port, sneak/use with the Spell in the offhand is the
        // explicit, player-controlled bind operation (no GUI packet trust).
        if(hand==InteractionHand.MAIN_HAND && player.isShiftKeyDown()){
            boolean ok=bind(held,player.getOffhandItem());
            player.displayClientMessage(Component.literal(ok
                ?"Spell bound to staff":"Hold a valid Spell in your offhand"),true);
            return ok?InteractionResultHolder.consume(held):InteractionResultHolder.fail(held);
        }
        ItemStack scroll=storedSpell(held);
        if(scroll.isEmpty())return InteractionResultHolder.fail(held);
        var helper=ArsMagicaAPI.get().getSpellHelper();
        ISpell spell=helper.getSpell(scroll);
        // Continuous/channelling casts require per-tick charge callbacks,
        // and are deliberately NOT claimed as implemented yet.
        if(!spell.isValid() || spell.isContinuous())return InteractionResultHolder.fail(held);
        float cost=spell.mana(player);
        if(!Float.isFinite(cost))return InteractionResultHolder.fail(held);
        cost=Math.max(1.0f,cost);
        float available=charge(held);
        if(available<cost)return InteractionResultHolder.fail(held);

        // This invokes the real Spell implementation and Forge spell
        // events. The staff pays the cost from its internal charge;
        // player mana/reagents are not deducted twice.
        SpellCastResult result=spell.cast(player,level,0,false,false);
        if(!result.isSuccess())return InteractionResultHolder.fail(held);
        float remaining=Math.max(0,available-cost);
        held.getOrCreateTag().putFloat(CHARGE_KEY,remaining);
        helper.setSpell(scroll,spell);
        held.getOrCreateTag().put(SPELL_KEY,scroll.save(new CompoundTag()));
        if(remaining<=0)held.shrink(1);
        return InteractionResultHolder.consume(held);
    }

    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,
                            List<Component> lines,TooltipFlag advanced){
        lines.add(Component.literal("Charge: "+(int)charge(stack)+" / "+capacity));
        if(stack.hasTag() && stack.getTag().contains(NAME_KEY,Tag.TAG_STRING))
            lines.add(Component.literal("Spell: "+stack.getTag().getString(NAME_KEY)));
    }
}
""",encoding="utf-8")

item=src/"common/init/AMItems.java"
s=item.read_text(encoding="utf-8")
anchor='    RegistryObject<SpellItem>                    SPELL                            = ITEMS.register("spell", SpellItem::new);'
if s.count(anchor)!=1:raise RuntimeError("CP8 v1.53 spell registry anchor drift")
addition='\n'.join(
  '    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseSpellStaffItem> '
  +field+' = ITEMS.register("'+name+'", () -> new '
  +'com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseSpellStaffItem('+str(charge)+'));'
  for field,name,charge in (
       ("SPELL_STAFF_LESSER","spell_staff_lesser",500),
       ("SPELL_STAFF_STANDARD","spell_staff_standard",1000),
       ("SPELL_STAFF_GREATER","spell_staff_greater",2000))
)
item.write_text(s.replace(anchor,anchor+"\n"+addition,1),encoding="utf-8")
# Staff art is provisional; do not claim historical atlas fidelity.
assets=root/"src/main/resources/assets/arsmagicalegacy"
for name in ("spell_staff_lesser","spell_staff_standard","spell_staff_greater"):
    model=assets/"models/item"/(name+".json")
    if model.exists():raise RuntimeError("CP8 staff model collision "+name)
    model.parent.mkdir(parents=True,exist_ok=True)
    model.write_text(json.dumps({"parent":"minecraft:item/handheld",
         "textures":{"layer0":"minecraft:item/blaze_rod"}},indent=2)+"\n",encoding="utf-8")
for locale,labels in (
    ("en_us",("Lesser Spell Staff","Standard Spell Staff","Greater Spell Staff")),
    ("de_de",("Kleiner Zauberstab","Standard-Zauberstab","Großer Zauberstab"))
):
    f=assets/"lang"/(locale+".json")
    d=json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for key,value in zip(("spell_staff_lesser","spell_staff_standard","spell_staff_greater"),labels):
        d["item.arsmagicalegacy."+key]=value
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";b=props.read_text(encoding="utf-8")
if b.count("mod_version=1.5.0-restored.152")!=1:
    raise RuntimeError("CP8 v1.53 follows v1.52")
props.write_text(b.replace("mod_version=1.5.0-restored.152",
                           "mod_version=1.5.0-restored.153"),encoding="utf-8")
print("CP8 v1.53 real server-authoritative instantaneous Spell Staff casting and bounded charges staged; no build.")
