#!/usr/bin/env python3
"""v0.60 CP5 invariants for actual client/server Keystone editor."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v060_keystone_editor.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path):return (base/path).read_text(encoding="utf-8")
item=read("common/item/EclipseKeystoneItem.java")
menu=read("common/menu/EclipseKeystoneMenu.java")
packet=read("network/EclipseKeystoneEditPacket.java")
screen=read("client/gui/EclipseKeystoneScreen.java")
block=read("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java")
game=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneEditorGameTests.java").read_text()
for mark in ['public static final String KEY="arsmagicalegacy:keystone_runes"',
    'PRESET_COUNT="numKeystoneCombinations"', 'MAX_PRESETS=16', 'MAX_NAME_LENGTH=24',
    'Combination_"+target+"_name"', 'Combination_"+target+"_metas"',
    'public static boolean hasRunes(Player player,int[] colors)',
    'needed[rune.getDyeColor().getId()]-=stack.getCount()',
    'public static boolean program(ItemStack stack,Player player,int[] colors)',
    'public static boolean saveCombination(', 'public static boolean deleteCombination(',
    'NetworkHooks.openScreen(server','new EclipseKeystoneMenu(id,inv,hand)']:
    assert mark in item,mark
for mark in ['extends AbstractContainerMenu','AMMenuTypes.KEYSTONE_EDITOR.get()',
    'return player==inventory.player','instanceof EclipseKeystoneItem',
    'return ItemStack.EMPTY','new Slot(inventory,40,-1000,-1000)',
    'boolean mayPickup(Player player)']:
    assert mark in menu,mark
for mark in ['implements IPacket','public static final int PROGRAM=0, SAVE=1, RECALL=2, DELETE=3',
    'buf.readUtf(EclipseKeystoneItem.MAX_NAME_LENGTH)',
    'context.getSender()','instanceof EclipseKeystoneMenu menu',
    'menu.stillValid(player)','EclipseKeystoneItem.hasRunes(player,colors)',
    'EclipseKeystoneItem.saveCombination(stack,name,colors)',
    'EclipseKeystoneItem.program(stack,player,combo.colors())',
    'menu.broadcastChanges()']:
    assert mark in packet,mark
for mark in ['extends AbstractContainerScreen<EclipseKeystoneMenu>',
    'new EclipseKeystoneEditPacket(', 'void cycle(int slot)',
    'Program Runes','Save','Recall','Forget',
    'EclipseKeystoneItem.getCombination(menu.keystone(),selectedPreset)',
    'DyeColor.byId(color).getName()']:
    assert mark in screen,mark
assert 'AMMenuTypes.KEYSTONE_EDITOR.get()' in read("client/ClientInit.java")
assert 'NETWORK_HANDLER.register(com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.ID' in read("ArsMagicaLegacy.java")
assert 'KEYSTONE_EDITOR = AMRegistries.MENU_TYPES.register("keystone_editor"' in read("common/init/AMMenuTypes.java")
assert 'public boolean isLocked()' in block
assert 'getLockKey()' in block
assert 'findDestination(level,pos,gate.code)' in block
for method in ('requiresActuallyOwnedRuneStacks','namedPresetsSurviveStackSaveReload','unsafePresetNamesAndColorsRejected','editorKeysWorkWithExistingKeystoneLocks'):
    assert method+"(GameTestHelper helper)" in game,method
assert game.count('@GameTest(template="empty"')==4
assert 'mod_version=1.5.0-restored.60' in (root/"gradle.properties").read_text()
print("PASS v0.60 item/menu/screen/server packet & legacy portal NBT invariants; four GameTests")
