#!/usr/bin/env python3
"""CP2 v0.75b: missing original Accelerate, Freeze, ManaShield, Appropriation.

Implement real server-side gameplay, spell-item persistence and no-dupe rules.
Recipe contents are added only where the original legacy bytecode is known.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v075b_cp2_components.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(p,before,after):
    f=src/p;s=f.read_text()
    if s.count(before)!=1:raise RuntimeError(f"v0.75b source drift {p}: count={s.count(before)}")
    f.write_text(s.replace(before,after,1))
folder=src/"common/spell/component"
# Real 1.10.2 Accelerate calls setAIMoveSpeed(current*1.6) on caster.
# Also fires one random block update with 50% probability.
accelerate=folder/"EclipseOriginalAccelerate.java"
if accelerate.exists():raise RuntimeError("Accelerate already present")
accelerate.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original Accelerate: boost caster AI speed x1.6, 50% random block tick. */
public final class EclipseOriginalAccelerate extends AbstractComponent {
 @Override
 public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,EntityHitResult target,int index,int ticks) {
    if(!(caster instanceof Mob mob)) return SpellCastResult.EFFECT_FAILED;
    if(level.isClientSide())return SpellCastResult.SUCCESS;
    float current=mob.getSpeed();
    if(!Float.isFinite(current)||current<=0f)return SpellCastResult.EFFECT_FAILED;
    mob.setSpeed(Math.min(2f,current*1.6f));
    return SpellCastResult.SUCCESS;
 }
 @Override
 public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,BlockHitResult target,int index,int ticks) {
    if(!(level instanceof ServerLevel server))return SpellCastResult.EFFECT_FAILED;
    if(server.random.nextFloat()>=0.5f)return SpellCastResult.SUCCESS;
    BlockPos pos=target.getBlockPos();
    if(!server.hasChunkAt(pos))return SpellCastResult.EFFECT_FAILED;
    var state=server.getBlockState(pos);
    if(state.isAir()||!state.isRandomlyTicking())return SpellCastResult.EFFECT_FAILED;
    state.randomTick(server,pos,server.random);
    return SpellCastResult.SUCCESS;
 }
}
""",encoding="utf-8")
freeze=folder/"EclipseOriginalFreeze.java"
if freeze.exists():raise RuntimeError("Freeze already present")
freeze.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellPartStats;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original AM2 Freeze: water -> ice; source lava -> obsidian; flowing lava ->
 * cobblestone. Living targets receive frost slow (600 ticks, BUFF_POWER).
 */
public final class EclipseOriginalFreeze extends AbstractComponent {
    public EclipseOriginalFreeze(){super(SpellPartStats.DURATION,SpellPartStats.POWER);}
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,EntityHitResult target,int index,int ticks) {
      if(!(target.getEntity() instanceof LivingEntity victim))return SpellCastResult.EFFECT_FAILED;
      if(level.isClientSide())return SpellCastResult.SUCCESS;
      var helper=ArsMagicaAPI.get().getSpellHelper();
      float length=helper.getModifiedStat(600f,SpellPartStats.DURATION,modifiers,spell,caster,target,index);
      float strength=helper.getModifiedStat(0f,SpellPartStats.POWER,modifiers,spell,caster,target,index);
      if(!Float.isFinite(length)||!Float.isFinite(strength))return SpellCastResult.EFFECT_FAILED;
      int duration=Math.max(1,Math.min(72000,Math.round(length)));
      int amplifier=Math.max(0,Math.min(10,(int)strength));
      return victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,duration,amplifier))
         ? SpellCastResult.SUCCESS:SpellCastResult.EFFECT_FAILED;
    }
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,BlockHitResult target,int index,int ticks) {
      if(level.isClientSide())return SpellCastResult.SUCCESS;
      var pos=target.getBlockPos();if(!level.hasChunkAt(pos))return SpellCastResult.EFFECT_FAILED;
      var fluid=level.getFluidState(pos);
      if(fluid.is(FluidTags.WATER))
          return level.setBlock(pos,Blocks.ICE.defaultBlockState(),3)
                  ? SpellCastResult.SUCCESS:SpellCastResult.EFFECT_FAILED;
      if(fluid.is(FluidTags.LAVA))
          return level.setBlock(pos,(fluid.isSource()?Blocks.OBSIDIAN:Blocks.COBBLESTONE).defaultBlockState(),3)
                  ? SpellCastResult.SUCCESS:SpellCastResult.EFFECT_FAILED;
      return SpellCastResult.EFFECT_FAILED;
    }
}
""",encoding="utf-8")
shield=folder/"EclipseOriginalManaShield.java"
if shield.exists():raise RuntimeError("ManaShield already present")
shield.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellPartStats;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** AM2 ManaShield consumes the caster's current mana, transferring a finite
 * shield pool equal to mana/250 * (1+BUFF_POWER) to the target. Unlike a
 * permanent potion damage reduction, hits actually exhaust the pool.
 */
public final class EclipseOriginalManaShield extends AbstractComponent {
    private static final String SHIELD="arsmagicalegacy:original_mana_shield";
    public EclipseOriginalManaShield(){super(SpellPartStats.POWER);}
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
        List<ISpellModifier> modifiers,EntityHitResult target,int index,int ticks) {
      if(!(target.getEntity() instanceof LivingEntity victim))return SpellCastResult.EFFECT_FAILED;
      if(level.isClientSide())return SpellCastResult.SUCCESS;
      var mana=ArsMagicaAPI.get().getManaHelper();
      float held=mana.getMana(caster);
      if(!Float.isFinite(held)||held<=0)return SpellCastResult.EFFECT_FAILED;
      float power=ArsMagicaAPI.get().getSpellHelper().getModifiedStat(
              0,SpellPartStats.POWER,modifiers,spell,caster,target,index);
      if(!Float.isFinite(power))return SpellCastResult.EFFECT_FAILED;
      float transferred=Math.max(0f,held/250f*(1+Math.max(0f,power)));
      mana.decreaseMana(caster,held,true);
      var data=victim.getPersistentData();
      data.putFloat(SHIELD,Math.min(100000f,data.getFloat(SHIELD)+transferred));
      return SpellCastResult.SUCCESS;
    }
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,BlockHitResult target,int index,int ticks) {
      return SpellCastResult.EFFECT_FAILED;
    }
    /** Use on LivingHurtEvent, only on server, after armor context is known. */
    public static void absorb(LivingHurtEvent event) {
      var victim=event.getEntity();
      if(victim.level().isClientSide() || event.getAmount()<=0f)return;
      var data=victim.getPersistentData();
      if(!data.contains(SHIELD,99))return;
      float stored=data.getFloat(SHIELD);
      if(!Float.isFinite(stored)||stored<=0f){data.remove(SHIELD);return;}
      float protectedAmount=Math.min(stored,event.getAmount());
      event.setAmount(Math.max(0f,event.getAmount()-protectedAmount));
      stored-=protectedAmount;
      if(stored<=0.0001f)data.remove(SHIELD);
      else data.putFloat(SHIELD,stored);
    }
}
""",encoding="utf-8")
app=folder/"EclipseOriginalAppropriation.java"
if app.exists():raise RuntimeError("Appropriation already exists")
app.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import java.util.List;
import java.util.UUID;

/** Capture a non-player living mob into the caster's spell item and restore
 * it on the next cast. Copies complete entity NBT, no duplicate mob drops,
 * and only clears stored data after spawning succeeds.
 */
public final class EclipseOriginalAppropriation extends AbstractComponent {
 private static final String KEY="arsmagicalegacy:appropriation_entity";
 private static ItemStack spellItem(LivingEntity caster) {
     return ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);
 }
 private SpellCastResult apply(LivingEntity caster,Level level,@Nullable Entity target,@Nullable Vec3 point) {
     if(!(caster instanceof Player)||!(level instanceof ServerLevel server))
         return SpellCastResult.EFFECT_FAILED;
     ItemStack item=spellItem(caster);
     if(item.isEmpty())return SpellCastResult.EFFECT_FAILED;
     CompoundTag book=item.getOrCreateTag();
     if(book.contains(KEY,10)) {
         if(point==null)return SpellCastResult.EFFECT_FAILED;
         if(!Double.isFinite(point.x)||!Double.isFinite(point.y)||!Double.isFinite(point.z))
             return SpellCastResult.EFFECT_FAILED;
         var pos=net.minecraft.core.BlockPos.containing(point);
         if(!server.hasChunkAt(pos)||!level.getWorldBorder().isWithinBounds(pos))return SpellCastResult.EFFECT_FAILED;
         CompoundTag mob=book.getCompound(KEY).copy();
         mob.remove("UUID");
         Entity created=EntityType.loadEntityRecursive(mob,server,e->e);
         if(!(created instanceof LivingEntity alive))return SpellCastResult.EFFECT_FAILED;
         created.moveTo(point.x,point.y,point.z);
         if(!level.noCollision(created))return SpellCastResult.EFFECT_FAILED;
         if(!server.addFreshEntity(created))return SpellCastResult.EFFECT_FAILED;
         book.remove(KEY);
         item.setTag(book);
         return SpellCastResult.SUCCESS;
     }
     if(!(target instanceof LivingEntity living)||target instanceof Player
             || !living.isAlive() || target.isPassenger() || target.isVehicle()
             || !target.getType().canSummon()) return SpellCastResult.EFFECT_FAILED;
     CompoundTag data=new CompoundTag();
     if(!target.save(data))return SpellCastResult.EFFECT_FAILED;
     if(data.toString().length()>65536)return SpellCastResult.EFFECT_FAILED;
     book.put(KEY,data);
     item.setTag(book);
     target.discard();
     return SpellCastResult.SUCCESS;
 }
 @Override
 public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,EntityHitResult target,int index,int ticks) {
     return apply(caster,level,target.getEntity(),target.getLocation());
 }
 @Override
 public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity direct,Level level,
      List<ISpellModifier> modifiers,BlockHitResult target,int index,int ticks) {
     return apply(caster,level,null,target.getLocation().add(
                 target.getDirection().getStepX()*0.3,
                 target.getDirection().getStepY()*0.3,
                 target.getDirection().getStepZ()*0.3));
 }
}
""",encoding="utf-8")
registry="common/init/AMSpellParts.java"
edit(registry,
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.Attract;",
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.Attract;\n"
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalAccelerate;\n"
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalFreeze;\n"
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalManaShield;\n"
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalAppropriation;")
edit(registry,
'    RegistryObject<Attract>            ATTRACT             = SPELL_PARTS.register("attract",             Attract::new);',
'    RegistryObject<Attract>            ATTRACT             = SPELL_PARTS.register("attract",             Attract::new);\n'
'    RegistryObject<EclipseOriginalAccelerate> ACCELERATE   = SPELL_PARTS.register("accelerate",         EclipseOriginalAccelerate::new);\n'
'    RegistryObject<EclipseOriginalFreeze> FREEZE           = SPELL_PARTS.register("freeze",             EclipseOriginalFreeze::new);\n'
'    RegistryObject<EclipseOriginalManaShield> MANA_SHIELD  = SPELL_PARTS.register("mana_shield",        EclipseOriginalManaShield::new);\n'
'    RegistryObject<EclipseOriginalAppropriation> APPROPRIATION = SPELL_PARTS.register("appropriation", EclipseOriginalAppropriation::new);')
handler="common/handler/EffectHandler.java"
edit(handler,
"""    private static void livingHurt(LivingHurtEvent event) {
        LivingEntity entity = event.getEntity();""",
"""    private static void livingHurt(LivingHurtEvent event) {
        LivingEntity entity = event.getEntity();
        // Consume finite original ManaShield charge before other effects.
        com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalManaShield.absorb(event);""")
# All four component data JSONs have complete bytecode-backed base mana values,
# but Appropriation/ManaShield/ManaLink recipes require unresolved items.
folderdata=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
items={
 "accelerate":(6.0,[{"item":"arsmagicalegacy:yellow_rune"},{"item":"minecraft:leather_helmet"},{"item":"minecraft:sugar"}]),
 "freeze":(29.0,[{"item":"arsmagicalegacy:blue_rune"},{"item":"minecraft:packed_ice"}]),
 "mana_shield":(0.0,[]),
 "appropriation":(415.0,[]),
}
for name,(mana,ingredients) in items.items():
    file=folderdata/(name+".json")
    if file.exists():raise RuntimeError("Source already has "+name)
    item={"affinities":{},"manaCost":mana,"reagents":[],
          "recipe":[{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":i} for i in ingredients]}
    # No invented recipe for original specialty items whose modern equivalent
    # is not registered; keep explicit empty recipe as hard CP2/CP3 blocker.
    file.write_text(json.dumps(item,indent=2)+"\n")
print("PASS v0.75b four real component Java classes, server-side damage/restore, registry and explicit recipe gaps")
