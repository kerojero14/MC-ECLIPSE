#!/usr/bin/env python3
"""CP5 source regression: nonzero Keystone rune locks and routing stay independent."""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: test_v059_keystone_lock_access.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
be=(src/"common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java").read_text()
block=(src/"common/block/keystone/EclipseKeystoneReceptacleBlock.java").read_text()
guard=(src/"common/block/keystone/EclipseKeystoneBreakProtection.java").read_text()
gt=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneLockGameTests.java").read_text()
for part in ('"arsmagicalegacy:gateway_lock_code"','private long lockKey;',
             'lockKey=data.getLong(LOCK_RUNES)','data.putLong(LOCK_RUNES,lockKey)',
             'private static boolean validRuneKey(long candidate)',
             '(candidate>>>48)!=0L','color<1L || color>16L',
             'public boolean canPlayerAccess(', 'getInventory().getContainerSize()',
             'EclipseKeystoneItem.getKey(candidate)==lockKey',
             'public boolean configureLock(long newKey)',
             'if(active || (newKey!=0L && !validRuneKey(newKey)))return false;',
             'lockKey=newKey;', 'setChanged();'):
    assert part in be,part
assert 'code=data.getLong(RUNES)' in be
assert 'data.putLong(RUNES,code)' in be
assert 'findDestination(level,pos,gate.code)' in be
assert 'EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)' in be
for part in ('if(!gate.canPlayerAccess(player))','if(player.isShiftKeyDown())',
             'gate.configureLock(newKey)','stack.isEmpty() && gate.configureLock(0L)',
             'if(gate.isActive())','gate.activate((ServerLevel)level,key)',
             '"Wrong Keystone: matching runes required"'):
    assert part in block,part
assert block.index('if(!gate.canPlayerAccess(player))')<block.index('if(gate.isActive())')
for part in ('@Mod.EventBusSubscriber','@SubscribeEvent',
             'BlockEvent.BreakEvent','event.getState().is(AMBlocks.KEYSTONE_RECEPTACLE.get())',
             'gate.isLocked()','event.setCanceled(true)'):
    assert part in guard,part
for method in ('keyInInventoryControlsAccess','lockPersistsInBlockEntityNbt',
               'invalidKeysCannotConfigureLock','lockedReceptaclesCannotBeBroken'):
    assert method+'(GameTestHelper helper)' in gt,method
assert gt.count('@GameTest(template="empty"')==4
assert 'EclipseKeystoneBreakProtection.onBreak(first)' in gt
assert 'first.isCanceled()' in gt
assert 'second.isCanceled()' in gt
assert 'mod_version=1.5.0-restored.59' in (root/"gradle.properties").read_text()
assert (root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseRestorationGameTests.java").exists()
assert (root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseSpecialSummonGameTest.java").exists()
print("PASS v0.59 lock key security, no route/NBT regressions and 4 Forge GameTests declared")
