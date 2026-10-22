#!/usr/bin/env python3
"""CP9.9 case-loss hotfix. Applies only to pinned CP9.7-derived Tier III source."""
from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
src=root/"src/main/java/dev/mceclipse/weaponcaseloot"
for name in ["WeaponCaseItem.java","TierThreeCaseItem.java"]:
    p=src/name
    data=p.read_text()
    pattern=r"            held\.shrink\(1\); //[^\n]*\n            if \(!player\.getInventory\(\)\.add\(reward\)\) \{\n(?:[^\n]*\n)*?            \}"
    repl="""            // When the last case empties the hand, inventory.add can insert the
            // reward in that slot; returning the old empty stack deletes it.
            // Replace the hand directly instead (both main hand and offhand).
            if (held.getCount() == 1) {
                player.setItemInHand(hand, reward);
            } else {
                held.shrink(1);
                if (!player.getInventory().add(reward)) {
                    player.drop(reward, false);
                }
            }"""
    data,n=re.subn(pattern,repl,data,count=1)
    if n!=1:raise RuntimeError("Could not patch case consume: "+name)
    old="return InteractionResultHolder.sidedSuccess(held, level.isClientSide);"
    if old not in data:raise RuntimeError("Cannot patch return for "+name)
    data=data.replace(old,"return InteractionResultHolder.sidedSuccess(player.getItemInHand(hand), level.isClientSide);")
    p.write_text(data)

# Standalone CP9.8 GitHub patch archive omits the optional CP9.4 test fixtures.
if (root/'tests/cp9_4_minecraft_stubs/net/minecraft/world/entity/player/Player.java').exists():
    p=root/"tests/cp9_4_minecraft_stubs/net/minecraft/world/entity/player/Player.java"
    s=p.read_text();old=" public void drop(ItemStack s,boolean includeName){drops.add(s);}"
    if old not in s:raise RuntimeError("Unexpected mock Player")
    s=s.replace(old," public void setItemInHand(InteractionHand h,ItemStack s){if(h==InteractionHand.MAIN_HAND)mainHand=s;else offHand=s;}\n"+old)
    p.write_text(s)

    p=root/"tests/cp9_4_minecraft_stubs/dev/mceclipse/weaponcaseloot/CP9_4_CaseRuntimeTest.java"
    s=p.read_text()
    start=s.index("  // Full inventory, offhand use:")
    end=s.index("  // No server side effects on client;",start)
    repl="""  // Last case must replace the hand with the reward even if inventory is full.
      Level fullLevel=new Level(false);ServerPlayer offhand=new ServerPlayer();offhand.inventory.isFull=true;
      ItemStack secondHeld=new ItemStack(caseItem,1);offhand.offHand=secondHeld;
      var finalHandResult=caseItem.use(fullLevel,offhand,InteractionHand.OFF_HAND);
      yes(offhand.offHand.getItem() instanceof TierThreeSwordItem,"last offhand case reward missing");
      yes(finalHandResult.result==offhand.offHand,"return stack can erase offhand reward");
      yes(offhand.drops.isEmpty()&&offhand.inventory.items.isEmpty(),"one last case must not drop");
      yes(offhand.offHand.getTag().contains("wcl_reveal_start"),"hand reward must reveal when ticked");
      ServerPlayer stacked=new ServerPlayer();stacked.inventory.isFull=true;
      stacked.offHand=new ItemStack(caseItem,3);
      caseItem.use(fullLevel,stacked,InteractionHand.OFF_HAND);
      yes(stacked.offHand.getCount()==2,"stacked offhand must consume exactly one");
      yes(stacked.drops.size()==1 && stacked.drops.get(0).getItem() instanceof TierThreeSwordItem,
           "full inventory stacked-case reward lost");
      ServerPlayer single=new ServerPlayer();single.mainHand=new ItemStack(caseItem,1);
      var singleResult=caseItem.use(new Level(false),single,InteractionHand.MAIN_HAND);
      yes(single.mainHand.getItem() instanceof TierThreeSwordItem,"single mainhand reward missing");
      yes(singleResult.result==single.mainHand,"response stack discarded mainhand reward");

    """
    s=s[:start]+repl+s[end:]
    if "ItemStack paused=pauser.inventory.items.get(0);" not in s:raise RuntimeError("Unexpected pause fixture")
    s=s.replace("ItemStack paused=pauser.inventory.items.get(0);","ItemStack paused=pauser.mainHand;")
    p.write_text(s)


p=root/"gradle.properties"
s=p.read_text();assert "mod_version=0.9.0-cp9_7" in s
p.write_text(s.replace("mod_version=0.9.0-cp9_7","mod_version=0.9.1-cp9_9").replace("mod_name=Weapon Case Loot (Tier III CP9.7)","mod_name=Weapon Case Loot (Tier III Hotfix CP9.9)"))
for p in (root/"scripts").glob("*.py"):
    s=p.read_text()
    s=s.replace("720241","720246")
    s=s.replace("'mod_version=0.9.0-cp9_7'","'mod_version=0.9.1-cp9_9'")
    s=s.replace(r"0\.9\.0-cp9_",r"0\.9\.[01]-cp9_")
    p.write_text(s)
print("CP9.9: both case types patched; regression fixtures and version updated.")
