#!/usr/bin/env python3
"""CP9 v1.82 – persist Life Guardian protected minion ownership across
save/reload, relink by UUID on dedicated server and time out orphan IDs
so stale world data cannot make the boss permanently invulnerable.
Original onUpdate actively manages minions; the 1.20.1 port lost the
set across reload, yielding an incorrect post-restart boss phase.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v182_cp9_life_guardian_minion_save_reload.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/LifeGuardian.java"
s=p.read_text(encoding="utf-8")
def once(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("Life Guardian v1.82 source drift "+repr(old[:100]))
 s=s.replace(old,new,1)
once("import net.minecraft.world.entity.EntityType;",
"""import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;""")
once("import java.util.Set;",
     "import java.util.Set;\nimport java.util.UUID;")
once("    public final Set<LivingEntity> minions = new HashSet<>();",
"""    public final Set<LivingEntity> minions = new HashSet<>();
    private final Set<UUID> cp9UnresolvedMinions = new HashSet<>();
    private int cp9MinionRestoreTicks;

    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        Set<UUID> ids=new HashSet<>(cp9UnresolvedMinions);
        for(LivingEntity mob:minions)
            if(mob!=null && !mob.isRemoved())ids.add(mob.getUUID());
        ListTag children=new ListTag();
        for(UUID id:ids){
            CompoundTag entry=new CompoundTag();
            entry.putUUID("UUID",id);
            children.add(entry);
        }
        tag.put("cp9LifeGuardianMinions",children);
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        minions.clear();
        cp9UnresolvedMinions.clear();
        cp9MinionRestoreTicks=0;
        ListTag children=tag.getList("cp9LifeGuardianMinions",Tag.TAG_COMPOUND);
        for(int i=0;i<children.size();i++){
            CompoundTag entry=children.getCompound(i);
            if(entry.hasUUID("UUID"))cp9UnresolvedMinions.add(entry.getUUID("UUID"));
        }
    }""")
once("""        if (!level().isClientSide()) {
            // Historical self-regeneration occurs every 40 server ticks.""",
"""        if (!level().isClientSide()) {
            if(!cp9UnresolvedMinions.isEmpty() && level() instanceof ServerLevel sl){
                for(UUID id:new HashSet<>(cp9UnresolvedMinions)){
                    Entity entity=sl.getEntity(id);
                    if(entity instanceof LivingEntity ally && ally.isAlive()){
                        minions.add(ally);
                        cp9UnresolvedMinions.remove(id);
                    }else if(entity!=null){
                        cp9UnresolvedMinions.remove(id);
                    }
                }
                // Old minion IDs must never grant permanent immunity when
                // minions were killed/unloaded during save or server crash.
                if(++cp9MinionRestoreTicks>200)cp9UnresolvedMinions.clear();
            }
            // Historical self-regeneration occurs every 40 server ticks.""")
once("""            && minions.stream().anyMatch(e->e!=null && e.isAlive() && !e.isRemoved()))
            return false;""",
"""            && (!cp9UnresolvedMinions.isEmpty()
                || minions.stream().anyMatch(e->e!=null && e.isAlive() && !e.isRemoved())))
            return false;""")
# Make combat minion lifetime scoped to this boss and prevent permanent
# hostile leftovers when Guardian dies or is removed.
needle="""    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {"""
replacement="""    @Override public void die(DamageSource source){
        super.die(source);
        if(!level().isClientSide()){
            for(LivingEntity ally:new HashSet<>(minions))
                if(ally!=null && ally.isAlive())ally.discard();
            minions.clear();
            cp9UnresolvedMinions.clear();
        }
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {"""
once(needle,replacement)
# The upstream Life Guardian can already have NBT overrides. Merge the
# minion UUID persistence into them rather than declaring duplicates.
import re
def merge_nbt_override(name):
 global s
 pattern=re.compile(r'(?m)^[ \t]*(?:@Override\s+)?(?:public|protected)\s+void\s+'+
                    re.escape(name)+r'\s*\(\s*CompoundTag\s+(\w+)\s*\)\s*\{')
 def methods():
  result=[]
  for m in pattern.finditer(s):
   depth=1;cursor=m.end()
   while depth and cursor<len(s):
    if s[cursor]=='{':depth+=1
    elif s[cursor]=='}':depth-=1
    cursor+=1
   if depth:raise RuntimeError("Life Guardian NBT braces unbalanced "+name)
   result.append((m,cursor,s[m.end():cursor-1]))
  return result
 found=methods()
 if len(found)==1:return
 if len(found)!=2:raise RuntimeError("Life Guardian NBT duplicate count "+name+": "+str(len(found)))
 tagged=[x for x in found if "cp9LifeGuardianMinions" in x[2]]
 if len(tagged)!=1:raise RuntimeError("Life Guardian cannot identify CP9 NBT override "+name)
 injected=tagged[0]
 arg=injected[0].group(1)
 body=injected[2]
 body=re.sub(r'\bsuper\.'+re.escape(name)+r'\s*\(\s*'+re.escape(arg)+r'\s*\)\s*;', '',body,count=1)
 # Remove the injected override (including its annotation) and find
 # the original again; do not disturb the existing serialization.
 start=injected[0].start();end=injected[1]
 s=s[:start]+s[end:]
 original=methods()
 if len(original)!=1:raise RuntimeError("Life Guardian original NBT method lost "+name)
 m,cursor,_=original[0]
 adapted=re.sub(r'\b'+re.escape(arg)+r'\b',m.group(1),body)
 s=s[:cursor-1]+adapted+'\n    '+s[cursor-1:]
merge_nbt_override("addAdditionalSaveData")
merge_nbt_override("readAdditionalSaveData")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.181")!=1:raise RuntimeError("CP9 v1.82 follows v1.81")
props.write_text(s.replace("mod_version=1.5.0-restored.181",
                           "mod_version=1.5.0-restored.182"),encoding="utf-8")
print("CP9 v1.82 Life Guardian minion UUID persistence/relink, 200tick orphan safety and death cleanup staged")
