#!/usr/bin/env python3
"""v0.72 CP1 – finish the book -> lectern seam on Forge 1.20.1.

The original 1.20.1 server EventHandler called SpellRecipeItem.getPageCount(),
which dereferenced ClientHelper.getLocalPlayer() even on a dedicated server.
Calculate recipe pages with the actual interacting Player from the server.
Reject invalid recipe books before lectern insertion and handle null automation.
"""
from pathlib import Path
import sys

if len(sys.argv)!=2:raise SystemExit("Usage: v072_cp1_lectern_server.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(path,before,after):
    p=src/path
    s=p.read_text(encoding="utf-8")
    if s.count(before)!=1:
        raise RuntimeError(f"v0.72 source drift {path}: {s.count(before)} occurrences of {before[:100]!r}")
    p.write_text(s.replace(before,after,1),encoding="utf-8")

item="common/item/SpellRecipeItem.java"
replace(item,
"""    public static boolean placeInLectern(ItemStack stack, Player player, Level level, BlockPos pos) {
        return ArsMagicaAPI.get().getSpellHelper().getSpell(stack) != ISpell.EMPTY && level.getBlockEntity(pos) instanceof LecternBlockEntity && LecternBlock.tryPlaceBook(player, level, pos, level.getBlockState(pos), stack);
    }""",
"""    public static boolean placeInLectern(ItemStack stack, Player player, Level level, BlockPos pos) {
        if (player == null || stack.isEmpty() || !stack.is(AMItems.SPELL_RECIPE.get())) return false;
        ISpell spell = ArsMagicaAPI.get().getSpellHelper().getSpell(stack);
        return spell != null && !spell.isEmpty() && spell.isValid()
                && level.getBlockEntity(pos) instanceof LecternBlockEntity
                && LecternBlock.tryPlaceBook(player, level, pos, level.getBlockState(pos), stack);
    }""")
replace(item,
"""    public static int getPageCount(ItemStack stack) {
        ISpell spell = ArsMagicaAPI.get().getSpellHelper().getSpell(stack);
        if (spell.isEmpty()) return 0;
        int result = 0;
        result += spell.shapeGroups().size();
        // The local player may not exist while a screen is loading.
        // The dedicated server must not resolve client-only classes.
        if (EffectiveSide.get().isClient()) {
            Player viewer = ClientHelper.getLocalPlayer();
            if (viewer != null && !AMUtil.reagentsToIngredients(spell.reagents(viewer)).isEmpty()) {
                result++;
            }
        }
        return result + 3;
    }""",
"""    /**
     * Safe both in integrated Minecraft and on a dedicated server.
     * Never resolve the client player while servicing a server lectern event.
     */
    public static int getPageCount(ItemStack stack, Player player) {
        ISpell spell = ArsMagicaAPI.get().getSpellHelper().getSpell(stack);
        if (spell == null || spell.isEmpty() || !spell.isValid()) return 0;
        int result = spell.shapeGroups().size();
        if (player != null && !AMUtil.reagentsToIngredients(spell.reagents(player)).isEmpty()) {
            result++;
        }
        return result + 3;
    }

    /** Compatibility entry point for existing client-only page widgets. */
    public static int getPageCount(ItemStack stack) {
        // Retain v0.36's effective-side guard: no client-only classes on a
        // dedicated Forge server, even when called by future addons.
        if (!EffectiveSide.get().isClient()) return getPageCount(stack, null);
        return getPageCount(stack, ClientHelper.getLocalPlayer());
    }""")
replace(item,
"""        return placeInLectern(pContext.getItemInHand(), Objects.requireNonNull(pContext.getPlayer()), level, pContext.getClickedPos()) ? InteractionResult.sidedSuccess(level.isClientSide()) : super.useOn(pContext);""",
"""        Player player = pContext.getPlayer();
        return player != null
                && placeInLectern(pContext.getItemInHand(), player, level, pContext.getClickedPos())
                ? InteractionResult.sidedSuccess(level.isClientSide()) : super.useOn(pContext);""")
event="common/handler/EventHandler.java"
replace(event,
"""        lectern.pageCount = SpellRecipeItem.getPageCount(stack);
        ArsMagicaLegacy.NETWORK_HANDLER.sendToPlayer(new OpenSpellRecipeGuiInLecternPacket(stack, pos, lectern.getPage()), player);""",
"""        // Server must use the interacting player, never ClientHelper's local
        // instance (null / classloading failure on dedicated Forge server).
        int pageCount = SpellRecipeItem.getPageCount(stack, player);
        if (pageCount <= 0) return;
        lectern.pageCount = pageCount;
        ArsMagicaLegacy.NETWORK_HANDLER.sendToPlayer(new OpenSpellRecipeGuiInLecternPacket(stack, pos, lectern.getPage()), player);""")

properties=root/"gradle.properties"
data=properties.read_text(encoding="utf-8")
version="mod_version=1.5.0-restored.71"
if data.count(version)!=1:raise RuntimeError("v0.72 must stack on v0.71")
properties.write_text(data.replace(version,"mod_version=1.5.0-restored.72"),encoding="utf-8")
print("PASS v0.72 CP1 lectern now uses real server player, validates book, and safely handles null automation player")
