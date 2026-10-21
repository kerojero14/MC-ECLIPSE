#!/usr/bin/env python3
"""v0.65 fixes two genuine v0.64 Forge GameTest failures.

Air: vanilla Player.drop places a Tarma Root near the mock player's eyes
(one block above the actual inlay ring); ItemDropRitualTrigger checks
item.getOnPos(), so the sample never saw the high-Y ring. Use exactly the
same real item + Forge PlayerTick ritual event as the successful Fire test.

Ender: older end_ritual .nbt can contain unrelated test fixture terrain.
Assemble exactly Patchouli's actual 5x5 coal/fires/gold-inlays/black-aurem
original multiblock in The End, preserving its 2-layer palette and rail
directions. Confirm the matcher before invoking the ritual.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v065_guardian_environment.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
file=base/"EclipseGuardianDimensionFixtures.java"
s=file.read_text(encoding="utf-8")
def change(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError(f"v0.65 fixture anchor count={s.count(old)} {old[:85]!r}")
    s=s.replace(old,new,1)

change('''import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;''','''import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.InlayBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.RailShape;''')

a=s.index('''        var player=helper.makeMockPlayer();''',s.index('''public static void air(GameTestHelper helper)'''))
b=s.index('''    /** The End's dimension type differs''',a)
s=s[:a]+'''        // Actual dropped item must be INSIDE the rune circle block.
        // MockPlayer.drop from eye height lands one block above and never
        // matches ItemDropRitualTrigger's item.getOnPos() condition.
        // No direct boss spawn or ritual bypass: invoke posts the real
        // Forge event and demands reagent consumption + entity spawn.
        if(!invoke(level,high,new ItemStack(AMItems.TARMA_ROOT.get()))
                || !has(level,high,AMEntities.AIR_GUARDIAN.get())){
            helper.fail("Air Guardian failed after real inlay/Y>=128 validation and Tarma Root item ritual");return;
        }
        helper.succeed();
    }

'''+s[b:]

a=s.index('''        transplant(helper,end,center,5);''')
b=s.index('''        if(!invoke(end,ring''',a)
s=s[:a]+'''        // Rebuild Patchouli's exact ENDER_GUARDIAN_SPAWN_STRUCTURE:
        // top: "  F  ", " 1N2 ", "FE0EF", " 3N4 ", "  F  ";
        // bottom: five complete coal-block rows. "0" is Black Aurem.
        // Avoid depending on old fixture NBT or unrelated End terrain.
        for(int dx=-2;dx<=2;dx++)for(int dz=-2;dz<=2;dz++) {
            end.setBlock(center.offset(dx,-1,dz),
                    Blocks.COAL_BLOCK.defaultBlockState(),2);
            end.setBlock(center.offset(dx,0,dz),
                    Blocks.AIR.defaultBlockState(),2);
        }
        end.setBlock(center,AMBlocks.BLACK_AUREM.get().defaultBlockState(),2);
        // Unlike ordinary rails, AM's inlay retains its direction when
        // placed with setBlock(...,2): neighbor notifications are deferred.
        for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++) {
            if(dx==0 && dz==0)continue;
            RailShape shape;
            if(dx==0)shape=RailShape.NORTH_SOUTH;
            else if(dz==0)shape=RailShape.EAST_WEST;
            else if(dx==-1 && dz==-1)shape=RailShape.SOUTH_EAST;
            else if(dx==1 && dz==-1)shape=RailShape.NORTH_EAST;
            else if(dx==-1)shape=RailShape.SOUTH_WEST;
            else shape=RailShape.NORTH_WEST;
            end.setBlock(center.offset(dx,0,dz),
                    AMBlocks.GOLD_INLAY.get().defaultBlockState()
                        .setValue(InlayBlock.SHAPE,shape),2);
        }
        for(int i=-2;i<=2;i+=4) {
            end.setBlock(center.offset(i,0,0),Blocks.FIRE.defaultBlockState(),2);
            end.setBlock(center.offset(0,0,i),Blocks.FIRE.defaultBlockState(),2);
        }
        BlockPos ring=findAnchor(end,center,PatchouliCompat.ENDER_GUARDIAN_SPAWN_RITUAL);
        if(ring==null) {
            helper.fail("Ender Guardian full coal/gold-inlay/fire/black-aurem ring still fails Patchouli matcher"
                +" end="+end.dimension().location()
                +" center="+end.getBlockState(center)
                +" nw="+end.getBlockState(center.offset(-1,0,-1))
                +" below="+end.getBlockState(center.below()));
            return;
        }
'''+s[b:]
file.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
ss=props.read_text(encoding="utf-8")
if ss.count("mod_version=1.5.0-restored.64")!=1:raise RuntimeError("v0.65 requires v0.64 base")
props.write_text(ss.replace("mod_version=1.5.0-restored.64","mod_version=1.5.0-restored.65"),encoding="utf-8")
print("PASS v0.65: Air drops at actual high-altitude rune anchor and original Ender 5x5 structure")
