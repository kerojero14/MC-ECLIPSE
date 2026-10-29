#!/usr/bin/env python3
"""CP8 v1.55 – real channelled Staff casting, safe reagent accounting,
and meter-paid recharging. Applied after v1.54; no GitHub Actions.
This is source code only; Java/Forge runtime acceptance still required.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v155_cp8_staff_channel_and_recharge.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/item/EclipseSpellStaffItem.java"
s=p.read_text(encoding="utf-8")
def swap(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("CP8 v1.55 anchor drift: "+repr(old[:100]))
    s=s.replace(old,new,1)

swap("import net.minecraft.world.entity.player.Player;",
     "import net.minecraft.world.entity.player.Player;\nimport net.minecraft.world.entity.LivingEntity;\nimport net.minecraft.world.item.UseAnim;")
# An uninitialized or stripped NBT tag must not refill a used staff for free.
swap('if(!staff.hasTag())return capacity;', 'if(!staff.hasTag())return 0;')
swap('if(!nbt.contains(CHARGE_KEY,Tag.TAG_FLOAT))return capacity;',
     'if(!nbt.contains(CHARGE_KEY,Tag.TAG_FLOAT))return 0;')
swap("""        if(level.isClientSide)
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
        return InteractionResultHolder.consume(held);""",
"""        // Sneak with a valid Spell offhand to bind, or with an empty
        // offhand to move REAL player mana into the staff 1:1.
        if(hand==InteractionHand.MAIN_HAND && player.isShiftKeyDown()){
            if(!player.getOffhandItem().isEmpty()){
                if(level.isClientSide)return InteractionResultHolder.sidedSuccess(held,true);
                boolean ok=bind(held,player.getOffhandItem());
                player.displayClientMessage(Component.literal(ok
                    ?"Spell bound to staff":"Hold a valid Spell in your offhand"),true);
                return ok?InteractionResultHolder.consume(held):InteractionResultHolder.fail(held);
            }
            if(level.isClientSide)return InteractionResultHolder.sidedSuccess(held,true);
            float missing=capacity-charge(held);
            var mana=ArsMagicaAPI.get().getManaHelper();
            float transfer=Math.min(100f,Math.min(missing,mana.getMana(player)));
            if(!Float.isFinite(transfer) || transfer<1f || !mana.decreaseMana(player,transfer,false))
                return InteractionResultHolder.fail(held);
            held.getOrCreateTag().putFloat(CHARGE_KEY,Math.min(capacity,charge(held)+transfer));
            return InteractionResultHolder.consume(held);
        }
        ItemStack scroll=storedSpell(held);
        if(scroll.isEmpty())return InteractionResultHolder.fail(held);
        ISpell spell=ArsMagicaAPI.get().getSpellHelper().getSpell(scroll);
        if(!spell.isValid())return InteractionResultHolder.fail(held);
        if(spell.isContinuous()){
            if(!level.isClientSide && !canAfford(player,spell,held))
                return InteractionResultHolder.fail(held);
            player.startUsingItem(hand);
            return InteractionResultHolder.consume(held);
        }
        if(level.isClientSide)return InteractionResultHolder.sidedSuccess(held,true);
        return castStored(level,player,held,scroll,spell,0)
            ?InteractionResultHolder.consume(held)
            :InteractionResultHolder.fail(held);""")
swap("""    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,""",
"""    /** Continuous shapes call exactly once per use-tick on the logical
     * server. Costs are debited separately for EVERY successful tick;
     * a failed/cancelled cast never consumes staff power or reagents.
     */
    @Override public int getUseDuration(ItemStack stack){return 72000;}
    @Override public UseAnim getUseAnimation(ItemStack stack){return UseAnim.BOW;}

    @Override public void onUseTick(Level level,LivingEntity entity,
                                    ItemStack staff,int remaining){
        if(level.isClientSide || !(entity instanceof Player player))return;
        ItemStack scroll=storedSpell(staff);
        if(scroll.isEmpty()){player.stopUsingItem();return;}
        ISpell spell=ArsMagicaAPI.get().getSpellHelper().getSpell(scroll);
        if(!spell.isValid() || !spell.isContinuous()){
            player.stopUsingItem();return;
        }
        int elapsed=Math.max(0,getUseDuration(staff)-remaining);
        if(!castStored(level,player,staff,scroll,spell,elapsed))
            player.stopUsingItem();
    }

    private boolean canAfford(Player player,ISpell spell,ItemStack staff){
        float required=spell.mana(player);
        if(!Float.isFinite(required))return false;
        required=Math.max(1.0f,required);
        var spellHelper=ArsMagicaAPI.get().getSpellHelper();
        return charge(staff)>=required
            && spellHelper.hasReagents(player,spell.reagents(player));
    }

    private boolean castStored(Level level,Player player,ItemStack staff,
                               ItemStack scroll,ISpell spell,int tick){
        if(level.isClientSide || !spell.isValid() || !canAfford(player,spell,staff))
            return false;
        float cost=Math.max(1.0f,spell.mana(player));
        if(!Float.isFinite(cost) || charge(staff)<cost)return false;
        // Spell.cast with consume=false skips vanilla mana/reagent
        // accounting. Explicitly enforce reagent availability above and
        // consume only after a successful result, once per tick.
        SpellCastResult result=spell.cast(player,level,tick,false,false);
        if(!result.isSuccess())return false;
        ArsMagicaAPI.get().getSpellHelper().consumeReagents(player,spell.reagents(player));
        float remaining=Math.max(0f,charge(staff)-cost);
        staff.getOrCreateTag().putFloat(CHARGE_KEY,remaining);
        ArsMagicaAPI.get().getSpellHelper().setSpell(scroll,spell);
        staff.getOrCreateTag().put(SPELL_KEY,scroll.save(new CompoundTag()));
        if(remaining<=0){
            player.stopUsingItem();
            staff.shrink(1);
        }
        return true;
    }

    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.154")!=1:raise RuntimeError("v1.55 must follow v1.54")
props.write_text(t.replace("mod_version=1.5.0-restored.154",
                           "mod_version=1.5.0-restored.155"),encoding="utf-8")
print("CP8 v1.55 staged channelled Staff, paid mana recharge, reagent-safe casts; no Forge/runtime tests.")
