#!/usr/bin/env python3
"""v0.71 CP1 – repair Oculus and Inscription Table progression when a player
already possesses the real Arcane Compendium (Patchouli book).

Preserves first-level magic progression, server-side authority, and mana/skill
level-up hooks. Recognizes the specific compendium's canonical item + book NBT;
no generic Patchouli book, arbitrary written book, or free unlock is accepted.
"""
from pathlib import Path
import sys
if len(sys.argv) != 2:
    raise SystemExit("Usage: v071_occulus_compendium_recovery.py arsmagica-upstream")
root = Path(sys.argv[1])
src = root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def edit(path, old, new):
    file=src/path
    s=file.read_text(encoding="utf-8")
    count=s.count(old)
    if count!=1:
        raise RuntimeError(f"v0.71 source drift: {path}: {old[:120]!r}, occurrences={count}")
    file.write_text(s.replace(old,new,1),encoding="utf-8")

magic="common/magic/MagicHelper.java"
edit(magic,
"""import net.minecraft.client.Minecraft;""",
"""import net.minecraft.client.Minecraft;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import java.util.Objects;""")
edit(magic,
"""    @Override
    public boolean knowsMagic(Player player) {
        return !Config.SERVER.REQUIRE_COMPENDIUM_CRAFTING.get() || player.isCreative() || player.isSpectator() || getLevel(player) > 0;
    }""",
"""    @Override
    public boolean knowsMagic(Player player) {
        return !Config.SERVER.REQUIRE_COMPENDIUM_CRAFTING.get() || player.isCreative() || player.isSpectator() || getLevel(player) > 0;
    }

    /**
     * Match this mod's actual Patchouli book, not every book using Patchouli's
     * shared item class. Allow unrelated extra NBT such as display metadata.
     * This is intentionally a canonical-tag subset check.
     */
    public static boolean isArcaneCompendium(ItemStack candidate) {
        ItemStack canonical=ArsMagicaAPI.get().getBookStack();
        if (canonical.isEmpty() || candidate.isEmpty()
                || !ItemStack.isSameItem(canonical,candidate)) return false;
        CompoundTag expected=canonical.getTag();
        CompoundTag actual=candidate.getTag();
        if (expected==null || expected.isEmpty()) {
            return ItemStack.isSameItemSameTags(canonical,candidate);
        }
        if (actual==null) return false;
        for (String key: expected.getAllKeys()) {
            if (!actual.contains(key) || !Objects.equals(expected.get(key),actual.get(key))) return false;
        }
        return true;
    }

    public static boolean hasArcaneCompendium(Player player) {
        for (int i=0; i<player.getInventory().getContainerSize(); i++) {
            if (isArcaneCompendium(player.getInventory().getItem(i))) return true;
        }
        return false;
    }

    /**
     * Reconcile a missed crafting event or a pre-existing/Creative-given
     * Compendium. Only server-side; use normal original level-up event,
     * skill-point rewards, attribute recalculation and capability sync.
     */
    public static boolean unlockFromCompendium(Player player) {
        if (player.level().isClientSide()) return false;
        MagicHelper helper=instance();
        if (helper.knowsMagic(player)) return true;
        if (!hasArcaneCompendium(player)) return false;
        helper.awardXp(player,0); // level 0 -> 1 via original zero-XP first-level rule
        return helper.knowsMagic(player);
    }""")
event="common/handler/EventHandler.java"
edit(event,
"""    private static void playerItemCrafted(PlayerEvent.ItemCraftedEvent event) {
        var api = ArsMagicaAPI.get();
        var helper = api.getMagicHelper();
        if (helper.knowsMagic(event.getEntity())) return;
        if (!ItemStack.isSameItemSameTags(api.getBookStack(), event.getCrafting())) return;
        helper.awardXp(event.getEntity(), 0);
    }""",
"""    private static void playerItemCrafted(PlayerEvent.ItemCraftedEvent event) {
        // Only the server may award the first magic level.
        if (event.getEntity().level().isClientSide()) return;
        var helper = ArsMagicaAPI.get().getMagicHelper();
        if (helper.knowsMagic(event.getEntity())) return;
        if (!MagicHelper.isArcaneCompendium(event.getCrafting())) return;
        helper.awardXp(event.getEntity(), 0);
    }""")
tick="common/handler/TickHandler.java"
edit(tick,
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAbilities;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAbilities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.MagicHelper;""")
edit(tick,
"""    private static void playerTickServerStart(final Player player) {
        manaAndBurnoutRegen(player);
        handleAbilities(player);
    }""",
"""    private static void playerTickServerStart(final Player player) {
        // Recover already-owned books / missed crafting events in survival,
        // without scanning every tick or granting levels repeatedly.
        if (player.tickCount % 20 == 0
                && !ArsMagicaAPI.get().getMagicHelper().knowsMagic(player)) {
            MagicHelper.unlockFromCompendium(player);
        }
        manaAndBurnoutRegen(player);
        handleAbilities(player);
    }""")
occulus="common/block/OcculusBlock.java"
edit(occulus,
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMStats;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMStats;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.MagicHelper;""")
edit(occulus,
"""        if (pLevel.isClientSide()) {
            var api = ArsMagicaAPI.get();
            if (!api.getMagicHelper().knowsMagic(pPlayer)) {
                pPlayer.sendSystemMessage(Component.translatable(TranslationConstants.PREVENT_BLOCK));
                pPlayer.sendSystemMessage(Component.literal(
                        "Craft the Arcane Compendium at a crafting table to unlock magic and the Occulus."));
            } else {
                api.openOcculusGui(pPlayer);
            }
            return InteractionResult.SUCCESS;
        } else {
            pPlayer.awardStat(AMStats.INTERACT_WITH_OCCULUS.get());
            return InteractionResult.CONSUME;
        }""",
"""        // Opening client-side before MagicSync arrives caused an Oculus
        // with an already-owned Compendium to appear permanently locked.
        // The server now verifies progression, repairs it when appropriate,
        // then sends the existing OpenOcculusGuiPacket to the client.
        if (pLevel.isClientSide()) return InteractionResult.SUCCESS;
        var api = ArsMagicaAPI.get();
        if (!api.getMagicHelper().knowsMagic(pPlayer)
                && !MagicHelper.unlockFromCompendium(pPlayer)) {
            pPlayer.sendSystemMessage(Component.translatable(TranslationConstants.PREVENT_BLOCK));
            pPlayer.sendSystemMessage(Component.literal(
                    "Craft or obtain the Arcane Compendium and keep it in your inventory to unlock magic and the Occulus."));
            return InteractionResult.FAIL;
        }
        api.openOcculusGui(pPlayer);
        pPlayer.awardStat(AMStats.INTERACT_WITH_OCCULUS.get());
        return InteractionResult.CONSUME;""")
inscription="common/block/inscriptiontable/InscriptionTableBlock.java"
edit(inscription,
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMStats;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMStats;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.MagicHelper;""")
edit(inscription,
"""        if (!api.getMagicHelper().knowsMagic(pPlayer)) {
            pPlayer.sendSystemMessage(Component.translatable(TranslationConstants.PREVENT_BLOCK));
            return InteractionResult.FAIL;
        }""",
"""        if (!api.getMagicHelper().knowsMagic(pPlayer)
                && !MagicHelper.unlockFromCompendium(pPlayer)) {
            pPlayer.sendSystemMessage(Component.translatable(TranslationConstants.PREVENT_BLOCK));
            return InteractionResult.FAIL;
        }""")

properties=root/"gradle.properties"
s=properties.read_text(encoding="utf-8")
old="mod_version=1.5.0-restored.70"
if s.count(old)!=1: raise RuntimeError("v0.71 requires stacked v0.70 checkout")
properties.write_text(s.replace(old,"mod_version=1.5.0-restored.71"),encoding="utf-8")
print("PASS v0.71: server-verified Compendium unlock, robust first-click Oculus, inscription gate, recovery + sync")
