#!/usr/bin/env python3
"""Static v0.61 validation: no ghost rune stacks, authoritative menu edits."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v061_keystone_inventory.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def rd(name):return (base/name).read_text(encoding="utf-8")
menu=rd("common/menu/EclipseKeystoneMenu.java")
screen=rd("client/gui/EclipseKeystoneScreen.java")
packet=rd("network/EclipseKeystoneEditPacket.java")
lockmenu=rd("common/menu/EclipseKeystoneLockMenu.java")
lockscreen=rd("client/gui/EclipseKeystoneLockScreen.java")
lockpacket=rd("network/EclipseKeystoneLockPacket.java")
block=rd("common/block/keystone/EclipseKeystoneReceptacleBlock.java")
be=rd("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java")
for marker in ('SimpleContainer runes=new SimpleContainer(RUNE_SLOTS)',
    'new RuneBagContainer(bagStack)',
    'new Slot(runes,i,xs[i],ys[i])',
    '@Override public int getMaxStackSize() {return 1;}',
    'new Slot(runeBag,i,',
    'new Slot(inventory,40,-1000,-1000)',
    'public int[] runeColors()',
    'stack.getCount()!=1',
    'public boolean program()',
    'keystone().getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,colors)',
    'public boolean save(String name)',
    'public boolean canRecall(int[] desired)',
    'if(--counts[color]<0)return false',
    'public boolean recall(int preset)',
    'runeBag.removeItem(i,1)',
    'inventory.removeItem(i,1)',
    '@Override public void removed(Player player)',
    'if(!inventory.add(stack))player.drop(stack,false)',
    'if(!moveItemStackTo(source,0,3,false))'):
    assert marker in menu,marker
assert 'return ItemStack.EMPTY;' in menu
assert 'inventory.add(stack);' not in menu.split('private boolean putAway')[1].split('private ItemStack takeOne')[0]
assert 'EclipseKeystoneItem.program(stack,player,colors)' not in packet
assert 'ok=menu.program();' in packet
assert 'ok=menu.save(name);' in packet
assert 'ok=menu.recall(preset);' in packet
assert 'new EclipseKeystoneEditPacket(' in screen
assert 'graphics.drawString(font,"RUNE BAG"' in screen
for marker in ('addDataSlot(new DataSlot()','gate.getLockKey()','gate.canPlayerAccess(player)',
    'player.distanceToSqr(', 'public int runeColor(int slot)'):
    assert marker in lockmenu,marker
for marker in ('Apply Keystone','Clear Lock','new EclipseKeystoneLockPacket(',
    'menu.runeColor(i)','DyeColor.byId(rune).getTextColor()'):
    assert marker in lockscreen,marker
for marker in ('instanceof EclipseKeystoneLockMenu menu','menu.position().equals(pos)',
    'menu.stillValid(player)', 'gate.canPlayerAccess(player)',
    'EclipseKeystoneItem.getKey(candidate)','gate.configureLock(key)'):
    assert marker in lockpacket,marker
assert 'NetworkHooks.openScreen(server' in block
assert 'new com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu' in block
assert 'public long getLockKey(){return lockKey;}' in be
assert 'KEYSTONE_LOCKABLE = AMRegistries.MENU_TYPES.register' in rd("common/init/AMMenuTypes.java")
assert 'NETWORK_HANDLER.register(com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneLockPacket.ID' in rd("ArsMagicaLegacy.java")
assert 'MenuScreens.register(AMMenuTypes.KEYSTONE_LOCKABLE.get()' in rd("client/ClientInit.java")
gt=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneInventoryGameTests.java").read_text()
assert gt.count('@GameTest(template="empty"')==3
for method in ('realSlotsConsumeNoRunesAndReturnOnClose','runeBagIsTheActualStorageAndPersists','lockMenuRespectsInventoryKeys'):
    assert method+'(GameTestHelper helper)' in gt
assert 'mod_version=1.5.0-restored.61' in (root/"gradle.properties").read_text()
print("PASS v0.61 3 physical rune slots, Rune Bag, authenticated lock GUI and 3 Forge GameTests")
