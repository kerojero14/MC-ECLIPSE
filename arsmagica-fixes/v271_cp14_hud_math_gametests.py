#!/usr/bin/env python3
"""CP14 v2.71 – dedicated-server-safe numeric HUD helper and tests.

GameTestServer must NEVER load Minecraft CLIENT HUD classes. The
pure fraction/width calculations are factored into a common,
client-independent helper and tested with six Forge GameTests.
Rendering/visual sprite coordinates remain client-only.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v271_cp14_hud_math_gametests.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
util=base/"common/util/EclipseCP14MeterMath.java"
util.parent.mkdir(parents=True,exist_ok=True)
if util.exists():raise RuntimeError("CP14 meter math class duplicate")
util.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.util;

/** Pure numeric HUD helper: safe on Minecraft Dedicated Server,
 * deliberately no client-side imports or static textures.
 */
public final class EclipseCP14MeterMath {
    private EclipseCP14MeterMath(){}
    public static double fraction(double value,double maximum){
        if(!Double.isFinite(value)||!Double.isFinite(maximum)||maximum<=0d)
            return 0d;
        return Math.min(1d,Math.max(0d,value/maximum));
    }
    public static int fillPixels(double value,double maximum,int width){
        if(width<=0)return 0;
        return Math.max(0,Math.min(width,(int)Math.round(
            width*fraction(value,maximum))));
    }
}
""",encoding="utf-8")
hud=base/"client/hud/AbstractHUD.java"
source=hud.read_text(encoding="utf-8")
needle='''    public static double cp14Fraction(double value,double maximum){
        if(!Double.isFinite(value)||!Double.isFinite(maximum)
            ||maximum<=0d)return 0d;
        return Math.min(1d,Math.max(0d,value/maximum));
    }'''
new='''    public static double cp14Fraction(double value,double maximum){
        return com.github.minecraftschurlimods.arsmagicalegacy.common.util
                .EclipseCP14MeterMath.fraction(value,maximum);
    }'''
if source.count(needle)!=1:raise RuntimeError("CP14 original HUD ratio anchor drift")
source=source.replace(needle,new,1)
needle='''        int draw=(int)Math.round((width-4)*ratio);'''
new='''        int draw=com.github.minecraftschurlimods.arsmagicalegacy.common.util
                   .EclipseCP14MeterMath.fillPixels(current,maximum,width-4);'''
if source.count(needle)!=1:raise RuntimeError("CP14 fill ratio anchor drift")
hud.write_text(source.replace(needle,new,1),encoding="utf-8")

tests=base/"test/EclipseCP14HudMathGameTests.java"
tests.parent.mkdir(parents=True,exist_ok=True)
if tests.exists():raise RuntimeError("CP14 HUD math GameTest duplicate")
tests.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.util.EclipseCP14MeterMath;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Dedicated-server-safe: no Minecraft.client imports. */
@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP14HudMathGameTests {
    @GameTest(template="empty",batch="eclipse_cp14_hud")
    public static void manaHalfProducesExactlyHalfBar(GameTestHelper h){
        if(EclipseCP14MeterMath.fillPixels(50,100,76)!=38){
            h.fail("Original mana HUD half fill changed");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_hud")
    public static void burnoutOverMaxNeverOverflows(GameTestHelper h){
        if(EclipseCP14MeterMath.fillPixels(500,100,76)!=76){
            h.fail("Overmax burnout overflows HUD");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_hud")
    public static void missingManaCapacityReturnsEmptyBar(GameTestHelper h){
        if(EclipseCP14MeterMath.fillPixels(50,0,76)!=0){
            h.fail("Zero mana capacity is not an empty bar");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_hud")
    public static void negativeValueNeverDrawsNegativePixels(GameTestHelper h){
        if(EclipseCP14MeterMath.fillPixels(-10,100,76)!=0){
            h.fail("Negative mana produced negative blit width");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_hud")
    public static void nonFiniteMeterValuesAreSafe(GameTestHelper h){
        if(EclipseCP14MeterMath.fillPixels(Double.POSITIVE_INFINITY,10,76)!=0
           ||EclipseCP14MeterMath.fillPixels(10,Double.NaN,76)!=0){
            h.fail("NaN/Infinity overflows Minecraft HUD");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_hud")
    public static void tinyHudWidthCannotDrawInvalidBlit(GameTestHelper h){
        if(EclipseCP14MeterMath.fillPixels(10,100,-3)!=0
           ||EclipseCP14MeterMath.fillPixels(10,100,0)!=0){
            h.fail("Zero/negative HUD bounds not rejected");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.270")!=1:
 raise RuntimeError("CP14 v2.71 must follow v2.70")
p.write_text(s.replace("mod_version=1.5.0-restored.270",
                       "mod_version=1.5.0-restored.271"),encoding="utf-8")
print("CP14 v2.71 pure HUD math for Forge dedicated servers + six GameTests DECLARED, none run")
