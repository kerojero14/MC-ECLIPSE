#!/usr/bin/env python3
"""v0.62 P0: faithful Forge GameTest world positioning and real spell layouts.

Restores a test spell matching game crafting (separate ShapeGroup/SpellStack)
and makes the Keystone lock GameTest check access from a physically nearby
player. This is NOT disabling tests or bypassing gameplay requirements.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v062_gametest_runtime_fixes.py arsmagica-upstream")
root=Path(sys.argv[1])
def change(path,old,new):
    p=root/path
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1: raise RuntimeError(f"v0.62 source anchor {path}: {old[:85]!r} count={s.count(old)}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")

# Production spell validation explicitly expects ShapeGroups containing only
# shapes and SpellStacks whose first entry is a COMPONENT. The historical
# upstream test puts SELF in the SpellStack, creating an invalid real spell.
path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/SkillLearnRitualTest.java"
change(path, "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;",
            "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;\n"
            "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;\n"
            "import java.util.Arrays;")
change(path,"""        ISpell spell = ArsMagicaAPI.get().makeSpell(SpellStack.of(parts));
        helper.runAfterDelay(2, () -> spell.cast(player, helper.getLevel(), 0, false, false));
        helper.runAfterDelay(10, () -> {
            if (ArsMagicaAPI.get().getSkillHelper().knows(player, skill)) {""",
"""        // Ars Magica spell format: SHAPES belong to ShapeGroup and the
        // first SpellStack element must be a COMPONENT. The old test's
        // SpellStack.of(SELF,...) was invalid and could not cast reliably.
        if (parts.length < 2 || parts[0] != AMSpellParts.SELF.get()) {
            helper.fail("Malformed skill ritual test recipe: missing SELF");return;
        }
        ISpell spell = ArsMagicaAPI.get().makeSpell(
                SpellStack.of(Arrays.copyOfRange(parts,1,parts.length)),
                ShapeGroup.of(parts[0]));
        if (!spell.isValid()) {
            helper.fail("The spell itself is invalid: " + skill);return;
        }
        helper.runAfterDelay(2, () -> spell.cast(player, helper.getLevel(), 0, false, false));
        helper.runAfterDelay(10, () -> {
            if (ArsMagicaAPI.get().getSkillHelper().knows(player, skill)) {""")

# Previous Lockable GUI test summoned mock player at GameTest origin, which
# may lie >8 blocks from the structure. Give it the precise in-world
# position of the placed receptacle before testing range + permission.
path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneInventoryGameTests.java"
change(path,"""        BlockPos position=helper.absolutePos(relative);
        if(!(helper.getLevel().getBlockEntity(position)""",
"""        BlockPos position=helper.absolutePos(relative);
        player.moveTo(position.getX()+0.5d,position.getY()+0.5d,position.getZ()+0.5d);
        if(!(helper.getLevel().getBlockEntity(position)""")

# Obelisk rituals made the same upstream mistake: PROJECTILE was placed
# in a SpellStack but must be an actual ShapeGroup; the generated spell
# then fails the format contract before a real Projectile cast.
path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/ObeliskConversionRitualTest.java"
change(path,
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;")
change(path,
    "PURIFICATION_SPELL = ArsMagicaAPI.get().makeSpell(List.of(), SpellStack.of(AMSpellParts.PROJECTILE.get(), AMSpellParts.LIGHT.get()), new CompoundTag());",
    "PURIFICATION_SPELL = ArsMagicaAPI.get().makeSpell(SpellStack.of(AMSpellParts.LIGHT.get()), ShapeGroup.of(AMSpellParts.PROJECTILE.get()));")
change(path,
    "CORRUPTION_SPELL = ArsMagicaAPI.get().makeSpell(List.of(), SpellStack.of(AMSpellParts.PROJECTILE.get(), AMSpellParts.FIRE_DAMAGE.get()), new CompoundTag());",
    "CORRUPTION_SPELL = ArsMagicaAPI.get().makeSpell(SpellStack.of(AMSpellParts.FIRE_DAMAGE.get()), ShapeGroup.of(AMSpellParts.PROJECTILE.get()));")
change(path,
    """        CORRUPTION_SPELL = ArsMagicaAPI.get().makeSpell(SpellStack.of(AMSpellParts.FIRE_DAMAGE.get()), ShapeGroup.of(AMSpellParts.PROJECTILE.get()));
    }""",
    """        CORRUPTION_SPELL = ArsMagicaAPI.get().makeSpell(SpellStack.of(AMSpellParts.FIRE_DAMAGE.get()), ShapeGroup.of(AMSpellParts.PROJECTILE.get()));
        if (!PURIFICATION_SPELL.isValid() || !CORRUPTION_SPELL.isValid())
            throw new IllegalStateException("Obelisk ritual GameTest built invalid projectile spells");
    }""")

# Ice Guardian used Forge's globally cached Minecraft FakePlayer instead of
# a GameTest-local player, unlike the other 9 boss tests. A cached player
# can be tied to a different simulation instance and fail proximity
# matching in EntitySummonTrigger. Use the same local fixture pattern.
path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java"
change(path,
    """        Player player = FakePlayerFactory.getMinecraft(serverlevel);
        player.moveTo(helper.absolutePos(new BlockPos(1, 4, 1)), 0, 90);""",
    """        Player player = helper.makeMockPlayer();
        player.moveTo(helper.absolutePos(new BlockPos(1, 4, 1)), 0, 90);""")

# Do not alter gameplay / ritual definitions, report remaining live failures.
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.61")!=1:raise RuntimeError("v0.62 expects 0.61")
props.write_text(s.replace("mod_version=1.5.0-restored.61","mod_version=1.5.0-restored.62"),encoding="utf-8")
print("PASS v0.62: real ShapeGroup+SpellStack skill/obelisk spells and near-block Keystone access")
