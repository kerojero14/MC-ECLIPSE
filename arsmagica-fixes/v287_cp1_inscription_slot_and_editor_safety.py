#!/usr/bin/env python3
"""CP1 v2.87: harden Inscription Table menu shift-click bounds and stale GUI
draft after successful extraction. Source patch, Forge tests deferred to CP15.
Runs AFTER CP14 v2.86, never duplicates earlier v0.70/v0.72b mechanics.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v287_cp1_inscription_slot_and_editor_safety.py upstream")
root=Path(sys.argv[1])
source=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(path,old,new):
    target=source/path
    code=target.read_text(encoding="utf-8")
    if code.count(old)!=1:raise RuntimeError(f"CP1 v2.87 source drift: {path} expected one target, found {code.count(old)}")
    target.write_text(code.replace(old,new,1),encoding="utf-8")

edit("common/block/inscriptiontable/InscriptionTableMenu.java",
"""    public ItemStack quickMoveStack(Player pPlayer, int pIndex) {
        Slot slot = slots.get(pIndex);""",
"""    public ItemStack quickMoveStack(Player pPlayer, int pIndex) {
        // Never trust a raw slot index from GUI/network integrations.
        // A corrupted/negative index must not crash the dedicated server
        // or shift items out of a menu the player can no longer use.
        if (pIndex < 0 || pIndex >= slots.size() || !stillValid(pPlayer))
            return ItemStack.EMPTY;
        Slot slot = slots.get(pIndex);""")

edit("client/gui/inscriptiontable/InscriptionTableScreen.java",
"""            if (screen.hadBook && screen.menu.getSpellRecipe()
                    .filter(ISpell::isValid).isPresent()) {
                // The server clears its data after success, and the client
                // must not re-send the old contents on close or next click.
                screen.clearEditorAfterWriting();
                screen.writtenBookTaken = true;
            }""",
"""            if (screen.hadBook) {
                // Slot sync can arrive AFTER the server has already cleared
                // the written recipe. Testing getSpellRecipe() here races
                // server-side state and could leave a stale spell editor
                // that re-sends its old draft on close. Transition from an
                // occupied slot to empty is the reliable signal.
                screen.clearEditorAfterWriting();
                screen.writtenBookTaken = true;
            }""")

props=root/"gradle.properties"
version=props.read_text(encoding="utf-8")
if version.count("mod_version=1.5.0-restored.286")!=1:
    raise RuntimeError("CP1 v2.87 must follow CP14 v2.86")
props.write_text(version.replace("mod_version=1.5.0-restored.286",
                                 "mod_version=1.5.0-restored.287",1),encoding="utf-8")
print("CP1 v2.87 source patch: invalid quickMove indices fail closed; stale inscription drafts cannot replay after book removal; no Minecraft tests run")
