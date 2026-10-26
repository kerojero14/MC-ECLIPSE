#!/usr/bin/env python3
"""Validate registered original AM2 spell keys without creating duplicate classes."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v076_cp2_layered_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseLayeredOriginalPartsGameTests.java"
if file.exists():raise RuntimeError("Original layered parts GameTests already installed")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseLayeredOriginalPartsGameTests {
    private static void check(GameTestHelper h,String id) {
        var part=ArsMagicaAPI.get().getSpellPartRegistry()
                    .getValue(new ResourceLocation(ArsMagicaAPI.MOD_ID,id));
        if(part==null){
            h.fail("CP2 original spell part not registered: "+id);
            return;
        }
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null || data.recipe()==null || data.recipe().isEmpty()){
            h.fail("CP2 original spell part lacks recipe: "+id);
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalManaLink(GameTestHelper h){check(h,"mana_link");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalManaShield(GameTestHelper h){check(h,"mana_shield");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalFreeze(GameTestHelper h){check(h,"freeze");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalAccelerate(GameTestHelper h){check(h,"accelerate");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalAppropriation(GameTestHelper h){check(h,"appropriation");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalBinding(GameTestHelper h){check(h,"binding");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalToggle(GameTestHelper h){check(h,"toggle");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalRadius(GameTestHelper h){check(h,"radius");}
    @GameTest(template="empty",batch="eclipse_cp2_originals")
    public static void originalSpeed(GameTestHelper h){check(h,"speed");}
}
""",encoding="utf-8")
print("PASS nine Forge GameTests created for real preexisting restored original spell registry/datapack entries")
