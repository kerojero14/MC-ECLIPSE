#!/usr/bin/env python3
"""Paket 3 CP10 v2.95 – real Light/Dark mage magic-tier promotion.

The v1.98 NPC tier hook only ran while bookTier()==0. A mage that met
the 15-level threshold first never reached tier 2 when a player later
reached 30. Preserve its historical 200-tick discovery, ensure tiers
may only increase, and persist the promoted value with existing NBT.
SOURCE patch, not a Forge build or a runtime test.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v295_cp10_mage_progressive_tiers.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/EclipseMageCombat.java"
s=p.read_text(encoding="utf-8")
old="""        if(tickCount%200==0 && bookTier()==0){
            var players=server.getEntitiesOfClass(Player.class,
                getBoundingBox().inflate(48),p->p.isAlive()&&!p.isSpectator());
            int max=0;
            for(Player p:players){
                int skill=com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI.get()
                  .getMagicHelper().getLevel(p);
                if(skill>max)max=skill;
            }
            if(max>=30)entityData.set(BOOK_TIER,2);
            else if(max>=15)entityData.set(BOOK_TIER,1);
        }
    }
    @Override public void addAdditionalSaveData(CompoundTag tag){"""
new="""        if(tickCount%200==0 && bookTier()<2){
            var players=server.getEntitiesOfClass(Player.class,
                getBoundingBox().inflate(48),p->p.isAlive()&&!p.isSpectator());
            int max=0;
            for(Player p:players){
                int skill=com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI.get()
                  .getMagicHelper().getLevel(p);
                if(skill>max)max=skill;
            }
            cp10PromoteTierFromPlayerLevel(max);
        }
    }

    /** Server-owned tier progression: a previously upgraded mage must
     * remain eligible for the next threshold (15 -> 30). No lowering on
     * player logout, death or chunk unload; current NBT keeps the tier.
     */
    public void cp10PromoteTierFromPlayerLevel(int playerLevel){
        if(level().isClientSide())return;
        int candidate=playerLevel>=30?2:playerLevel>=15?1:0;
        if(candidate>bookTier())entityData.set(BOOK_TIER,candidate);
    }

    @Override public void addAdditionalSaveData(CompoundTag tag){"""
# Previous restoration layers can change whitespace/comments in the
# original AI method. Match its logic, not one exact multiline string.
import re
if s.count(old)==1:
 s=s.replace(old,new,1)
else:
 tick=re.compile(r'if\s*\(\s*tickCount\s*%\s*200\s*==\s*0\s*&&\s*bookTier\(\)\s*==\s*0\s*\)')
 hits=list(tick.finditer(s))
 if len(hits)!=1:
  raise RuntimeError("CP10 mage tier v2.95 tick guard drift: "+str(len(hits)))
 s=s[:hits[0].start()]+tick.sub('if(tickCount%200==0 && bookTier()<2)',s[hits[0].start():],count=1)
 # Replace only the two original threshold assignments.
 threshold=re.compile(
  r'if\s*\(\s*max\s*>=\s*30\s*\)\s*entityData\.set\(BOOK_TIER\s*,\s*2\s*\)\s*;'
  r'\s*else\s+if\s*\(\s*max\s*>=\s*15\s*\)\s*entityData\.set\(BOOK_TIER\s*,\s*1\s*\)\s*;')
 if len(threshold.findall(s))!=1:
  raise RuntimeError("CP10 mage tier v2.95 threshold drift")
 s=threshold.sub('cp10PromoteTierFromPlayerLevel(max);',s,count=1)
 if 'void cp10PromoteTierFromPlayerLevel(' not in s:
  hook='    @Override public void addAdditionalSaveData(CompoundTag tag){'
  if s.count(hook)!=1:
   raise RuntimeError("CP10 mage tier v2.95 save hook drift")
  method='''    /** Promote NPC spellbook tier monotonically at magic levels 15 and 30. */
    public void cp10PromoteTierFromPlayerLevel(int playerLevel){
        if(level().isClientSide())return;
        int candidate=playerLevel>=30?2:playerLevel>=15?1:0;
        if(candidate>bookTier())entityData.set(BOOK_TIER,candidate);
    }

'''
  s=s.replace(hook,method+hook,1)
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.294")!=1:
 raise RuntimeError("CP10 v2.95 must follow Paket 2 v2.94")
props.write_text(v.replace("mod_version=1.5.0-restored.294",
                            "mod_version=1.5.0-restored.295",1),encoding="utf-8")
print("CP10 v2.95 mage-tier 0 -> 1 -> 2 can now progress as nearby player magic grows; Forge not run")
