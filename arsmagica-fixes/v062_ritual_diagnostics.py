#!/usr/bin/env python3
"""Keep all failing tests required; emit the actual spell/Keystone failure cause.

v0.62 runtime instrumentation is solely for diagnosing GameTest failures.
No abilities, spell casts or game logic get artificial success.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v062_ritual_diagnostics.py arsmagica-upstream")
root=Path(sys.argv[1])
def change(path,old,new):
 p=root/path
 s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError(f"diagnostic source changed {path}: {old[:90]} count {s.count(old)}")
 p.write_text(s.replace(old,new,1),encoding="utf-8")
path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/SkillLearnRitualTest.java"
change(path,"import java.util.Arrays;",
"""import java.util.Arrays;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import com.github.minecraftschurlimods.arsmagicalegacy.api.event.SpellEvent;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.skill.SkillHelper;
import net.minecraftforge.common.MinecraftForge;""")
change(path,"""        helper.runAfterDelay(2, () -> spell.cast(player, helper.getLevel(), 0, false, false));
        helper.runAfterDelay(10, () -> {""",
"""        AtomicInteger componentEvents=new AtomicInteger();
        Consumer<SpellEvent.Cast.Component> probe=event -> {
            if(event.getEntity()==player)componentEvents.incrementAndGet();
        };
        MinecraftForge.EVENT_BUS.addListener(probe);
        SpellCastResult[] cast={null};
        helper.runAfterDelay(2, () -> cast[0]=spell.cast(player, helper.getLevel(), 0, false, false));
        helper.runAfterDelay(10, () -> {
            MinecraftForge.EVENT_BUS.unregister(probe);""")
change(path,
"""                helper.fail("Player does not know " + skill);""",
"""                helper.fail("Player does not know " + skill
                    + " cast=" + cast[0] + " components=" + componentEvents.get()
                    + " capability=" + player.getCapability(SkillHelper.getCapability()).isPresent()
                    + " spellValid=" + spell.isValid());""")

# Obelisk tests: report the actual spell casting status if the block
# transformation does not occur, not just "Block missing".
path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/ObeliskConversionRitualTest.java"
change(path,"import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;",
"""import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;""")
change(path,"""        // cast spell
        helper.runAfterDelay(4, () -> {
            player.lookAt(EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(absoluteCenter));
            CORRUPTION_SPELL.cast(player, serverlevel, 0, false, false);
        });""",
"""        // cast spell
        SpellCastResult[] cast={null};
        helper.runAfterDelay(4, () -> {
            player.lookAt(EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(absoluteCenter));
            cast[0]=CORRUPTION_SPELL.cast(player, serverlevel, 0, false, false);
        });""")
change(path,'helper.assertBlock(center.above(), block -> block == AMBlocks.BLACK_AUREM.get(), "Black aurem not found");',
'''helper.assertBlock(center.above(), block -> block == AMBlocks.BLACK_AUREM.get(), "Black aurem not found, cast=" + cast[0]);''')
change(path,"""        // cast spell
        helper.runAfterDelay(4, () -> {
            player.lookAt(EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(absoluteCenter));
            PURIFICATION_SPELL.cast(player, serverlevel, 0, false, false);
        });""",
"""        // cast spell
        SpellCastResult[] cast={null};
        helper.runAfterDelay(4, () -> {
            player.lookAt(EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(absoluteCenter));
            cast[0]=PURIFICATION_SPELL.cast(player, serverlevel, 0, false, false);
        });""")
change(path,'helper.assertBlock(center, block -> block == AMBlocks.CELESTIAL_PRISM.get(), "Celestial Prism not found");',
'''helper.assertBlock(center, block -> block == AMBlocks.CELESTIAL_PRISM.get(), "Celestial Prism not found, cast=" + cast[0]);''')

path="src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneInventoryGameTests.java"
change(path,'helper.fail("Unprotected lockable menu not accessible");return;',
            'helper.fail("Unprotected lockable menu not accessible distance="+player.distanceToSqr(position.getX()+.5d,position.getY()+.5d,position.getZ()+.5d)+" level="+player.level().dimension()+" gate="+gate.isLocked());return;')
change(path,'helper.fail("Locked menu accessible without matching Keystone");return;',
            'helper.fail("Locked menu accessible without matching Keystone: locked="+gate.isLocked()+" access="+gate.canPlayerAccess(player));return;')
change(path,'helper.fail("Matching Keystone failed lockable menu authorization");return;',
            'helper.fail("Matching Keystone failed lockable menu authorization: key="+EclipseKeystoneItem.getKey(keystone)+" lock="+gate.getLockKey()+" access="+gate.canPlayerAccess(player)+" distance="+player.distanceToSqr(position.getX()+.5d,position.getY()+.5d,position.getZ()+.5d));return;')
print("PASS v0.62 diagnostic probes: keep gameplay assertions; expose cast status, component events and key access state")
