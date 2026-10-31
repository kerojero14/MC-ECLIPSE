#!/usr/bin/env python3
"""CP10 v1.94 – Mana Elemental genuine mana reserve / persistence.

The historical EntityManaElemental calls setMagicLevelWithMana(15) on
spawn and kills itself at <=0 mana. This port already registers 300
MAX_MANA in v1.86 but never initializes the normal ManaHelper capability:
the mob would have zero mana from birth. Reuse its REAL Forge ManaHelper
capability, initialize once, save a precise mana snapshot, restore it
on server tick AFTER capability deserialization and kill the elemental
when legitimately exhausted. Never grant free mana on every reload.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v194_cp10_mana_elemental_resource_persistence.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/EclipseManaElemental.java"
s=src.read_text(encoding="utf-8")
old="""import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;"""
new="""import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;"""
if s.count(old)!=1:raise RuntimeError("CP10 Mana entity import anchor changed")
s=s.replace(old,new,1)
old="""    public static AttributeSupplier.Builder createAttributes(){
        return EclipseOriginalElemental.createAttributes(Kind.MANA);
    }
}"""
new="""    public static AttributeSupplier.Builder createAttributes(){
        return EclipseOriginalElemental.createAttributes(Kind.MANA);
    }

    // The actual ManaHelper capability is authoritative. The snapshot is
    // only used at spawn/load as a bounded bridge across 1.20.1 Forge's
    // entity attribute/capability deserialization order.
    private boolean cp10ManaInitialized;
    private boolean cp10RestorePending=true;
    private float cp10SavedMana=300f;

    public float manaAmount(){
        return ArsMagicaAPI.get().getManaHelper().getMana(this);
    }

    @Override public void aiStep(){
        if(level() instanceof ServerLevel && cp10RestorePending){
            var mana=ArsMagicaAPI.get().getManaHelper();
            float max=mana.getMaxMana(this);
            if(Float.isFinite(max) && max>0f){
                mana.setMana(this,Math.max(0f,
                    Math.min(max,Float.isFinite(cp10SavedMana)?cp10SavedMana:0f)));
                cp10ManaInitialized=true;
                cp10RestorePending=false;
            }
        }
        if(level() instanceof ServerLevel && cp10ManaInitialized
           && manaAmount()<=0f && isAlive()){
            // Historic EntityManaElemental self-destructs on depletion.
            hurt(damageSources().generic(),500f);
            return;
        }
        super.aiStep();
    }

    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putBoolean("cp10ManaInitialized",cp10ManaInitialized);
        float current=cp10RestorePending?cp10SavedMana:manaAmount();
        tag.putFloat("cp10ManaSnapshot",Float.isFinite(current)?
            Math.max(0f,Math.min(300f,current)):0f);
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        cp10ManaInitialized=tag.getBoolean("cp10ManaInitialized");
        cp10SavedMana=tag.contains("cp10ManaSnapshot",5)
            ?Math.max(0f,Math.min(300f,tag.getFloat("cp10ManaSnapshot")))
            :300f;
        cp10RestorePending=true;
    }
}"""
if s.count(old)!=1:raise RuntimeError("CP10 Mana entity footer changed")
src.write_text(s.replace(old,new,1),encoding="utf-8")

# Prevent use of an utterly exhausted Mana Elemental in the ranged
# manager within the same tick. No new mana-helper or capability added.
p=src.parent/"EclipseOriginalElemental.java"
s=p.read_text(encoding="utf-8")
old="""        }else if(kind==Kind.MANA && rangedCooldown==0
           && target instanceof Player player
           && distanceToSqr(target)<=25){"""
new="""        }else if(kind==Kind.MANA && rangedCooldown==0
           && target instanceof Player player
           && this instanceof EclipseManaElemental manaElemental
           && manaElemental.manaAmount()>0f
           && distanceToSqr(target)<=25){"""
if s.count(old)!=1:raise RuntimeError("CP10 v1.86 drain condition changed")
p.write_text(s.replace(old,new,1),encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.193")!=1:raise RuntimeError("CP10 v1.94 follows v1.93")
props.write_text(s.replace("mod_version=1.5.0-restored.193","mod_version=1.5.0-restored.194"),encoding="utf-8")
print("CP10 v1.94 ManaElemental initialized with actual ManaHelper 300 max, snapshot saved/restored, dies only on real depletion; no Forge build")
