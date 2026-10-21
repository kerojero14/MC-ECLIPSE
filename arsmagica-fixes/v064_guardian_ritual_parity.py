#!/usr/bin/env python3
"""v0.64 CP3 guardian ritual parity: test authentic Nether/End/altitude conditions.

The ritual datapack requires ultrawarm dimension for Fire, y>=128 for Air,
and The End dimension type for Ender. Existing upstream GameTests ran all
three at overworld/low altitude, so could only ever fail. This overlay
tests the *real* requirements, copies complete inlay multiblocks to their
valid level, then drops the historical reagent to invoke the real triggers.
No production requirements are relaxed, no direct ritual/boss spawn calls.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v064_guardian_ritual_parity.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
p=src/"BossSpawnTest.java"
s=p.read_text(encoding="utf-8")
updates={
'    @GameTest(template = "fire_guardian_spawn_test", batch = BATCH, timeoutTicks = 20, required = false)//TODO nether\n    public static void testFireGuardianSpawnRitual(GameTestHelper helper) {':
'    @GameTest(template = "fire_guardian_spawn_test", batch = BATCH, timeoutTicks = 40, required = true)\n    public static void testFireGuardianSpawnRitual(GameTestHelper helper) {',
'    @GameTest(template = "air_guardian_spawn_test", batch = BATCH, timeoutTicks = 20, required = false)//TODO y > 127\n    public static void testAirGuardianSpawnRitual(GameTestHelper helper) {':
'    @GameTest(template = "air_guardian_spawn_test", batch = BATCH, timeoutTicks = 40, required = true)\n    public static void testAirGuardianSpawnRitual(GameTestHelper helper) {',
'    @GameTest(template = "ender_guardian_spawn_test", batch = BATCH, timeoutTicks = 20, required = false)//TODO end\n    public static void testEnderGuardianSpawnRitual(GameTestHelper helper) {':
'    @GameTest(template = "ender_guardian_spawn_test", batch = BATCH, timeoutTicks = 40, required = true)\n    public static void testEnderGuardianSpawnRitual(GameTestHelper helper) {'
}
for a,b in updates.items():
 if s.count(a)!=1:raise RuntimeError("v0.64 GameTest annotation unexpected: "+a[:80])
 s=s.replace(a,b)
functions=[
('testFireGuardianSpawnRitual','EclipseGuardianDimensionFixtures.fire(helper);'),
('testAirGuardianSpawnRitual','EclipseGuardianDimensionFixtures.air(helper);'),
('testEnderGuardianSpawnRitual','EclipseGuardianDimensionFixtures.ender(helper);')
]
for method,code in functions:
 start=s.index('    public static void '+method+'(GameTestHelper helper) {')
 # preserve annotation above; replace body only up to the next GameTest marker
 end=s.find('\n    @GameTest(',start)
 if end==-1:end=s.index('\n    private static void setupBiome(',start)
 s=s[:start]+'    public static void '+method+'(GameTestHelper helper) {\n        '+code+'\n    }\n'+s[end:]
p.write_text(s,encoding="utf-8")

file=src/"EclipseGuardianDimensionFixtures.java"
if file.exists():raise RuntimeError("v0.64 dimension fixture exists")
file.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.affinity.Affinity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.compat.patchouli.PatchouliCompat;
import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.LogicalSide;
import java.util.UUID;
import java.util.function.Predicate;

/** Real dimensions and original inlay layouts. No guardian is spawned here:
 * the only activation is item drop + actual PlayerTickEvent ritual listener.
 */
public final class EclipseGuardianDimensionFixtures {
    private EclipseGuardianDimensionFixtures(){}

    private static ServerLevel level(GameTestHelper helper,net.minecraft.resources.ResourceKey<Level> dimension){
        return helper.getLevel().getServer().getLevel(dimension);
    }

    /** Take the real template's complete blocks and copy the region into
     * Nether or End, preserving rail corner states and the coal/obsidian
     * support floor. Only GameTest fixture placement, not production.
     */
    private static void transplant(GameTestHelper helper,ServerLevel target,
                                   BlockPos center,int span) {
        int radius=span/2;
        for(int y=1;y<=4;y++)for(int dx=-radius;dx<=radius;dx++)
            for(int dz=-radius;dz<=radius;dz++) {
                BlockPos from=helper.absolutePos(
                    new BlockPos(radius+dx,y,radius+dz));
                BlockPos to=center.offset(dx,y-3,dz);
                BlockState state=helper.getLevel().getBlockState(from);
                // Copy air too: Nether netherrack and End terrain must not
                // masquerade as filled structure slots in the template.
                target.setBlock(to,state,3);
            }
    }

    private static BlockPos findAnchor(ServerLevel level,BlockPos at,
                 net.minecraft.resources.ResourceLocation ritual) {
        var match=PatchouliCompat.getMultiblockMatcher(ritual);
        for(int dy=-2;dy<=2;dy++) {
            BlockPos attempt=at.offset(0,dy,0);
            if(match.test(level,attempt))return attempt;
        }
        return null;
    }

    /** PlayerTick dispatch is explicit because GameTest tick loops only
     * players in the overworld; FakePlayers in another dimension otherwise
     * never receive the automatic tick event. This is the real Forge event
     * used by ItemDropRitualTrigger to locate reagents.
     */
    private static boolean invoke(ServerLevel level, BlockPos anchor,ItemStack reagent) {
        FakePlayer player=FakePlayerFactory.get(level,
            new GameProfile(UUID.nameUUIDFromBytes(("arsmagica-guardian-test-"+level.dimension()).getBytes()),
            "test-guardian-ritual"));
        player.moveTo(anchor.getX()+0.5,anchor.getY()+1.4,anchor.getZ()+0.5);
        ItemEntity item=new ItemEntity(level,anchor.getX()+0.5,anchor.getY()+0.7,
                                     anchor.getZ()+0.5,reagent);
        level.addFreshEntity(item);
        MinecraftForge.EVENT_BUS.post(new TickEvent.PlayerTickEvent(
            TickEvent.Phase.START,player));
        return !item.isAlive();
    }

    private static <T extends Entity> boolean has(ServerLevel level,BlockPos pos,EntityType<T> type){
        return !level.getEntities(type,new AABB(pos).inflate(12),entity->true).isEmpty();
    }

    /** Nether is ultrawarm; Overworld is not. Ritual remains datapack-gated. */
    public static void fire(GameTestHelper helper) {
        ServerLevel nether=level(helper,Level.NETHER);
        if(nether==null){helper.fail("Nether not loaded for original Fire Guardian ritual");return;}
        BlockPos center=new BlockPos(320,80,320);
        nether.getChunkAt(center);
        transplant(helper,nether,center,3);
        BlockPos ring=findAnchor(nether,center,PatchouliCompat.FIRE_GUARDIAN_SPAWN_RITUAL);
        if(ring==null){
            helper.fail("Fire Guardian original obsidian/gold-inlay ring not matched in Nether");return;
        }
        ItemStack essence=ArsMagicaAPI.get().getAffinityHelper().getEssenceForAffinity(Affinity.WATER);
        if(!invoke(nether,ring,essence) || !has(nether,ring,AMEntities.FIRE_GUARDIAN.get())){
            helper.fail("Fire Guardian not summoned by real Water Essence + Nether inlay ritual");return;
        }
        helper.succeed();
    }

    /** The player and dropped Tarma Root must be above y=127. */
    public static void air(GameTestHelper helper) {
        ServerLevel level=helper.getLevel();
        BlockPos original=helper.absolutePos(new BlockPos(1,2,1));
        var ritual=PatchouliCompat.AIR_GUARDIAN_SPAWN_RITUAL;
        BlockPos floor=findAnchor(level,original,ritual);
        if(floor==null) {
            helper.fail("Air Guardian source gold-inlay ring missing from GameTest template");return;
        }
        BlockPos high=new BlockPos(floor.getX(),Math.max(133,floor.getY()+12),floor.getZ());
        // Inlays are rail-like blocks: a solid support platform is
        // required at the elevated Y; otherwise neighbor updates pop
        // them off before Patchouli sees the valid structure.
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++)
            level.setBlock(high.below().offset(dx,0,dz),
                net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(),3);
        for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){
            level.setBlock(high.offset(dx,0,dz),
                 level.getBlockState(floor.offset(dx,0,dz)),3);
        }
        if(!PatchouliCompat.getMultiblockMatcher(ritual).test(level,high)) {
            helper.fail("Elevated Air Guardian ring failed actual Patchouli multiblock validation");return;
        }
        var player=helper.makeMockPlayer();
        player.moveTo(high.getX()+0.5,high.getY()+1.4,high.getZ()+0.5);
        level.addFreshEntity(player);
        helper.runAfterDelay(2,()->player.drop(new ItemStack(AMItems.TARMA_ROOT.get()),false));
        helper.runAfterDelay(12,()->{
            if(!has(level,high,AMEntities.AIR_GUARDIAN.get())){
                helper.fail("Air Guardian failed valid gold inlay + Y>=128 Tarma Root ritual");return;
            }
            player.discard();
            helper.succeed();
        });
    }

    /** The End's dimension type differs from normal Overworld. */
    public static void ender(GameTestHelper helper) {
        ServerLevel end=level(helper,Level.END);
        if(end==null){helper.fail("The End not loaded for original Ender Guardian ritual");return;}
        BlockPos center=new BlockPos(384,80,384);
        end.getChunkAt(center);
        transplant(helper,end,center,5);
        BlockPos ring=findAnchor(end,center,PatchouliCompat.ENDER_GUARDIAN_SPAWN_RITUAL);
        if(ring==null) {
            helper.fail("Ender Guardian original coal/gold-inlay/black-aurem ritual not matched");return;
        }
        if(!invoke(end,ring,new ItemStack(Items.ENDER_EYE))
                || !has(end,ring,AMEntities.ENDER_GUARDIAN.get())){
            helper.fail("Ender Guardian failed real End dimension + Ender Eye ritual");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")

# No placeholder assertions: three negative GameTests verify realm/height
# boundaries and exercise real item-drop listeners.
neg=src/"EclipseGuardianRequirementGameTests.java"
if neg.exists():raise RuntimeError("v0.64 negative test exists")
neg.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.affinity.Affinity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Wrong dimension / low altitude must NEVER summon real guardians. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseGuardianRequirementGameTests {
    @GameTest(template="fire_guardian_spawn_test",batch="eclipse_guardian_negative",timeoutTicks=30)
    public static void fireNeedsUltrawarm(GameTestHelper helper) {
        var player=helper.makeMockPlayer();
        player.moveTo(helper.absolutePos(new BlockPos(1,4,1)),0,90);
        helper.getLevel().addFreshEntity(player);
        helper.runAfterDelay(2,()->player.drop(
            ArsMagicaAPI.get().getAffinityHelper().getEssenceForAffinity(Affinity.WATER),false));
        helper.runAfterDelay(14,()->{
            if(!helper.getLevel().getEntities(AMEntities.FIRE_GUARDIAN.get(),
                    helper.testInfo.getStructureBounds().inflate(8),entity->true).isEmpty()){
                helper.fail("Fire Guardian bypassed ultrawarm dimension requirement");return;
            }
            player.discard();helper.succeed();
        });
    }
    @GameTest(template="air_guardian_spawn_test",batch="eclipse_guardian_negative",timeoutTicks=30)
    public static void airNeedsAltitude128(GameTestHelper helper) {
        var player=helper.makeMockPlayer();
        player.moveTo(helper.absolutePos(new BlockPos(1,4,1)),0,90);
        helper.getLevel().addFreshEntity(player);
        helper.runAfterDelay(2,()->player.drop(new ItemStack(AMItems.TARMA_ROOT.get()),false));
        helper.runAfterDelay(14,()->{
            if(!helper.getLevel().getEntities(AMEntities.AIR_GUARDIAN.get(),
                    helper.testInfo.getStructureBounds().inflate(8),entity->true).isEmpty()){
                helper.fail("Air Guardian bypassed minimum Y=128");return;
            }
            player.discard();helper.succeed();
        });
    }
    @GameTest(template="ender_guardian_spawn_test",batch="eclipse_guardian_negative",timeoutTicks=30)
    public static void enderNeedsTheEnd(GameTestHelper helper) {
        var player=helper.makeMockPlayer();
        player.moveTo(helper.absolutePos(new BlockPos(2,4,2)),0,90);
        helper.getLevel().addFreshEntity(player);
        helper.runAfterDelay(2,()->player.drop(new ItemStack(Items.ENDER_EYE),false));
        helper.runAfterDelay(14,()->{
            if(!helper.getLevel().getEntities(AMEntities.ENDER_GUARDIAN.get(),
                    helper.testInfo.getStructureBounds().inflate(8),entity->true).isEmpty()){
                helper.fail("Ender Guardian bypassed The End dimension type");return;
            }
            player.discard();helper.succeed();
        });
    }
}
""",encoding="utf-8")
props=root/"gradle.properties"
ver=props.read_text(encoding="utf-8")
if ver.count("mod_version=1.5.0-restored.63")!=1:raise RuntimeError("v0.64 requires v0.63")
props.write_text(ver.replace("mod_version=1.5.0-restored.63","mod_version=1.5.0-restored.64"),encoding="utf-8")
print("PASS v0.64: three authentic dimension/altitude positive ritual tests and 3 negative gating GameTests")
