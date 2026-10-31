#!/usr/bin/env python3
"""CP9 v1.76 – restore functional historical Guardian rare-reward items:
Life Ward, Lightning Charm, Nature Guardian Scythe and Winter Arm.

These are real original behaviors from Mithion/ArsMagica2 ItemLifeWard,
ItemLightningCharm, ItemNatureGuardianSickle, ItemWinterGuardianArm,
using the existing 1.20.1 returning NatureScythe/WintersGrasp projectiles,
not decorative placeholders. Boss drop tables are wired separately.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v176_cp9_original_guardian_relic_items.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def create(rel,code):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP9 duplicate Guardian relic class "+rel)
 p.write_text(code,encoding="utf-8")
def replace(rel,old,new):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP9 v1.76 anchor "+rel+" "+repr(old[:110]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")

create("common/item/EclipseLifeWardItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Original ItemLifeWard: a hotbar ward generates ONE absorption health
 * point every 80 ticks, limited to 20. No mana/items invented as fuel.
 */
public final class EclipseLifeWardItem extends Item {
    public EclipseLifeWardItem(){super(new Item.Properties().stacksTo(1));}
    @Override public void inventoryTick(ItemStack stack,Level level,Entity entity,
                                        int slot,boolean selected){
        super.inventoryTick(stack,level,entity,slot,selected);
        if(level.isClientSide() || !(entity instanceof Player player)
            || slot<0 || slot>=9 || player.tickCount%80!=0)return;
        float absorption=player.getAbsorptionAmount();
        if(Float.isFinite(absorption) && absorption<20f)
            player.setAbsorptionAmount(Math.min(20f,absorption+1f));
    }
}
""")
create("common/item/EclipseLightningCharmItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Original ItemLightningCharm: sneak + use toggles NBT IsActive and
 * attracts dropped items within 16 x/z, 5 y after 10 item ticks. Works
 * server side even in a backpack slot (original inventoryTick semantics).
 */
public final class EclipseLightningCharmItem extends Item {
    private static final String ACTIVE="IsActive";
    public EclipseLightningCharmItem(){super(new Item.Properties().stacksTo(1));}
    public static boolean active(ItemStack charm){
        return charm.hasTag() && charm.getTag().getByte(ACTIVE)==1;
    }
    @Override public InteractionResultHolder<ItemStack> use(Level level,Player player,
                                               InteractionHand hand){
        ItemStack charm=player.getItemInHand(hand);
        if(!player.isShiftKeyDown())return InteractionResultHolder.pass(charm);
        if(!level.isClientSide())
            charm.getOrCreateTag().putByte(ACTIVE,(byte)(active(charm)?0:1));
        return InteractionResultHolder.sidedSuccess(charm,level.isClientSide());
    }
    @Override public boolean isFoil(ItemStack stack){
        return active(stack) || super.isFoil(stack);
    }
    @Override public void inventoryTick(ItemStack stack,Level level,Entity entity,
                                         int slot,boolean selected){
        super.inventoryTick(stack,level,entity,slot,selected);
        if(level.isClientSide() || !(entity instanceof Player player) || !active(stack)
           || player.tickCount%4!=0 || !player.isAlive())return;
        AABB reach=player.getBoundingBox().inflate(16,5,16);
        for(ItemEntity item:level.getEntitiesOfClass(ItemEntity.class,reach,
             e->e.isAlive() && e.tickCount>=10)){
            Vec3 offset=player.position().add(0,0.25,0).subtract(item.position());
            if(offset.lengthSqr()<0.01)continue;
            Vec3 motion=offset.normalize().scale(0.35);
            if(motion.y>0)motion=new Vec3(motion.x,0,motion.z);
            item.setDeltaMovement(item.getDeltaMovement().scale(0.2).add(motion));
            item.setPickUpDelay(0);
            item.hurtMarked=true;
        }
    }
}
""")
create("common/item/EclipseGuardianThrownRelicItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.NatureScythe;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.WintersGrasp;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.level.Level;

/** Original boss equipment: Nature Sickle + Winter Guardian Arm.
 * Both have historical melee bonus and spend 250 player mana to launch
 * an already-registered returning projectile. Throws remove one item;
 * the projectile carries the ItemStack and returns it to its owner.
 */
public final class EclipseGuardianThrownRelicItem extends SwordItem {
    public enum Kind { NATURE_SCYTHE, WINTER_ARM }
    private final Kind kind;
    public EclipseGuardianThrownRelicItem(Kind kind){
        super(Tiers.IRON,kind==Kind.NATURE_SCYTHE?7:6,-2.4f,
              new Properties().stacksTo(1));
        this.kind=kind;
    }
    @Override public boolean hurtEnemy(ItemStack stack,LivingEntity target,
                                        LivingEntity attacker){
        if(kind==Kind.WINTER_ARM && !target.level().isClientSide())
            target.addEffect(new MobEffectInstance(
                MobEffects.MOVEMENT_SLOWDOWN,60,3));
        // Historical items are durable boss relics, not finite-use swords.
        return true;
    }
    @Override public InteractionResultHolder<ItemStack> use(Level level,Player player,
                                              InteractionHand hand){
        ItemStack held=player.getItemInHand(hand);
        if(level.isClientSide())return InteractionResultHolder.sidedSuccess(held,true);
        var mana=ArsMagicaAPI.get().getManaHelper();
        boolean creative=player.getAbilities().instabuild;
        if(!creative && (!Float.isFinite(mana.getMana(player))
           || mana.getMana(player)<250f))
            return InteractionResultHolder.fail(held);
        ItemStack returnCopy=held.copy();returnCopy.setCount(1);
        Entity projectile;
        if(kind==Kind.NATURE_SCYTHE){
            NatureScythe scythe=AMEntities.NATURE_SCYTHE.get().create(level);
            if(scythe==null)return InteractionResultHolder.fail(held);
            scythe.setOwner(player);
            scythe.setStack(returnCopy);
            projectile=scythe;
        }else{
            WintersGrasp arm=AMEntities.WINTERS_GRASP.get().create(level);
            if(arm==null)return InteractionResultHolder.fail(held);
            arm.setOwner(player);
            arm.setStack(returnCopy);
            projectile=arm;
        }
        projectile.setPos(player.getX(),player.getEyeY()-.25,player.getZ());
        projectile.setDeltaMovement(player.getLookAngle().scale(2.0));
        if(!level.addFreshEntity(projectile))return InteractionResultHolder.fail(held);
        if(!creative && !mana.decreaseMana(player,250f,false)){
            projectile.discard();
            return InteractionResultHolder.fail(held);
        }
        if(!creative)held.shrink(1);
        return InteractionResultHolder.consume(held);
    }
}
""")

p=src/"common/init/AMItems.java";s=p.read_text(encoding="utf-8")
anchor='    RegistryObject<SpellItem>                    SPELL                            = ITEMS.register("spell", SpellItem::new);'
if s.count(anchor)!=1:raise RuntimeError("CP9 items anchor drift")
namespace="com.github.minecraftschurlimods.arsmagicalegacy.common.item."
entries=[
  '    RegistryObject<'+namespace+'EclipseLifeWardItem> LIFE_WARD = ITEMS.register("life_ward", '+namespace+'EclipseLifeWardItem::new);',
  '    RegistryObject<'+namespace+'EclipseLightningCharmItem> LIGHTNING_CHARM = ITEMS.register("lightning_charm", '+namespace+'EclipseLightningCharmItem::new);',
]
for const,ID,kind in (("NATURE_SCYTHE","nature_scythe","NATURE_SCYTHE"),("WINTER_ARM","winter_arm","WINTER_ARM")):
 entries.append('    RegistryObject<'+namespace+'EclipseGuardianThrownRelicItem> '+const+
    ' = ITEMS.register("'+ID+'", () -> new '+namespace+
    'EclipseGuardianThrownRelicItem('+namespace+'EclipseGuardianThrownRelicItem.Kind.'+kind+'));')
p.write_text(s.replace(anchor,anchor+"\n"+"\n".join(entries),1),encoding="utf-8")

p=src/"common/init/EclipseOriginalCreativeVisibility.java";s=p.read_text(encoding="utf-8")
anchor="            event.accept(AMItems.SPELL_STAFF_MAGITECH);"
if s.count(anchor)!=1:raise RuntimeError("CP9 Creative magitech staff anchor drift")
s=s.replace(anchor,anchor+"\n"+ "\n".join(
 "            event.accept(AMItems."+name+");"
 for name in ("LIFE_WARD","LIGHTNING_CHARM","NATURE_SCYTHE","WINTER_ARM")),1)
p.write_text(s,encoding="utf-8")

assets=root/"src/main/resources/assets/arsmagicalegacy"
for k,label,de,vanilla in (
 ("life_ward","Life Ward","Lebensschutz","minecraft:item/heart_of_the_sea"),
 ("lightning_charm","Lightning Charm","Blitzamulett","minecraft:item/amethyst_shard"),
 ("nature_scythe","Nature Scythe","Natursichel","minecraft:item/iron_hoe"),
 ("winter_arm","Winter Guardian Arm","Winterwächter-Arm","minecraft:item/snowball")
):
 model=assets/"models/item"/(k+".json")
 model.parent.mkdir(parents=True,exist_ok=True)
 if model.exists():
    # Existing restored models may already contain richer artwork than
    # the temporary vanilla preview. v1.79 installs historical PNGs.
    existing=json.loads(model.read_text(encoding="utf-8"))
    if not isinstance(existing,dict) or not isinstance(existing.get("parent"),str):
        raise RuntimeError("CP9 invalid existing Guardian relic model "+k)
    print("CP9 preserved existing Guardian relic model:",k)
 else:
    model.write_text(json.dumps({"parent":"minecraft:item/handheld",
       "textures":{"layer0":vanilla}},indent=2)+"\n",encoding="utf-8")
 for lang,title in (("en_us",label),("de_de",de)):
    p=assets/"lang"/(lang+".json")
    obj=json.loads(p.read_text(encoding="utf-8"))
    obj["item.arsmagicalegacy."+k]=title
    p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.175")!=1:raise RuntimeError("CP9 v1.76 follows v1.75")
props.write_text(s.replace("mod_version=1.5.0-restored.175","mod_version=1.5.0-restored.176"),encoding="utf-8")
print("CP9 v1.76 four original functional Guardian reward items registered: Life Ward, Lightning Charm, Nature Scythe, Winter Arm.")
