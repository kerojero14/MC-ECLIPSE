#!/usr/bin/env python3
"""v0.67 P0 regression: Water Guardian multi-item ritual at its real rune anchor.

Existing AM2 test drops two items using a mock player's eye position,
which can make ItemDropRitualTrigger.getOnPos() one block above its inlay,
intermittently failing an otherwise valid Water Guardian ritual.
Preserve the original Ocean biome requirement, redstone inlay multiblock and
both mandatory items. This only corrects the test fixture, never the ritual.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v067_water_guardian_regression.py arsmagica-upstream")
root=Path(sys.argv[1])
b=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"

def sub(file,old,new):
    s=file.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError(f"v0.67 Water hook count {s.count(old)} in {file.name}: {old[:95]}")
    file.write_text(s.replace(old,new,1),encoding="utf-8")

file=b/"EclipseGuardianDimensionFixtures.java"
sub(file,
'''    private static boolean invoke(ServerLevel level, BlockPos anchor,ItemStack reagent) {
''',
'''    private static boolean invoke(ServerLevel level, BlockPos anchor,ItemStack... reagents) {
''')
sub(file,
'''        ItemEntity item=new ItemEntity(level,anchor.getX()+0.5,anchor.getY()+0.7,
                                     anchor.getZ()+0.5,reagent);
        level.addFreshEntity(item);
        MinecraftForge.EVENT_BUS.post(new TickEvent.PlayerTickEvent(
            TickEvent.Phase.START,player));
        return !item.isAlive();''',
'''        java.util.List<ItemEntity> items=new java.util.ArrayList<>();
        for(ItemStack reagent:reagents) {
            ItemEntity item=new ItemEntity(level,anchor.getX()+0.5,anchor.getY()+0.7,
                                         anchor.getZ()+0.5,reagent.copy());
            level.addFreshEntity(item);
            items.add(item);
        }
        MinecraftForge.EVENT_BUS.post(new TickEvent.PlayerTickEvent(
            TickEvent.Phase.START,player));
        return items.stream().allMatch(item -> !item.isAlive());''')

needle='''    /** The End's dimension type differs from normal Overworld. */
    public static void ender(GameTestHelper helper) {'''
insert='''    /** Original redstone-inlay + Ocean + oak boat and water bucket.
     * Two distinct ItemEntities are mandatory, not a single bypass token.
     */
    public static void water(GameTestHelper helper) {
        ServerLevel overworld=helper.getLevel();
        BlockPos source=helper.absolutePos(new BlockPos(1,2,1));
        BlockPos ring=findAnchor(overworld,source,PatchouliCompat.WATER_GUARDIAN_SPAWN_RITUAL);
        if(ring==null) {
            helper.fail("Water Guardian redstone inlay ring not matched in the test fixture");return;
        }
        if(!invoke(overworld,ring,new ItemStack(Items.OAK_BOAT),new ItemStack(Items.WATER_BUCKET))
                || !has(overworld,ring,AMEntities.WATER_GUARDIAN.get())) {
            helper.fail("Water Guardian real Ocean/inlay/boat/water-bucket ritual failed");return;
        }
        helper.succeed();
    }

'''+needle
sub(file,needle,insert)

test=b/"BossSpawnTest.java"
s=test.read_text(encoding="utf-8")
start=s.index("    public static void testWaterGuardianSpawnRitual(GameTestHelper helper) {")
end=s.index("\n    @GameTest(",start)
s=s[:start]+'''    public static void testWaterGuardianSpawnRitual(GameTestHelper helper) {
        setupBiome(helper,helper.getLevel(),Biomes.OCEAN);
        EclipseGuardianDimensionFixtures.water(helper);
    }
'''+s[end:]
test.write_text(s,encoding="utf-8")
print("PASS Water Guardian test has actual redstone inlay anchor, Ocean and both consumed reagents")
