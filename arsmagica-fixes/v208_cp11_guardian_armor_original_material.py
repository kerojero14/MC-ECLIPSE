#!/usr/bin/env python3
"""CP11 v2.08 – historical Guardian Armor base material and visible soulbinding.

Original Mithion ItemsCommonProxy constructs ALL four Guardian armor
pieces with ArmorMaterial.GOLD (even Earth Guardian Armor), while the
v1.77 partial port accidentally used NETHERITE for Earth. Correct
historical base material. Original ItemEarthGuardianArmor.getArmorDisplay
overrides the UI to 16 armor icons; this does NOT prove a 16-defense
Forge attribute, and remains a CP14 HUD issue.
The loot-preserving Soulbound flag from v2.06 is shown in tooltips.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v208_cp11_guardian_armor_original_material.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/item/EclipseGuardianArmorItem.java"
s=p.read_text(encoding="utf-8")
old="""        super(kind==Kind.EARTH_ARMOR?ArmorMaterials.NETHERITE:ArmorMaterials.GOLD,
            slot(kind),new Properties().stacksTo(1).rarity(Rarity.EPIC));"""
new="""        // Original ItemsCommonProxy uses ArmorMaterial.GOLD for all
        // four Guardian relics. 16 Earth armor HUD icons are a distinct
        // Forge HUD override (CP14), not a netherite armor attribute.
        super(ArmorMaterials.GOLD,
            slot(kind),new Properties().stacksTo(1).rarity(Rarity.EPIC));"""
# Java requires super(...) as FIRST statement, comments are fine.
if s.count(old)!=1:raise RuntimeError("CP11 original Guardian material anchor drift")
s=s.replace(old,new,1)
before="""import net.minecraft.world.item.Rarity;"""
after="""import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.network.chat.Component;
import java.util.List;
import org.jetbrains.annotations.Nullable;"""
if s.count(before)!=1:raise RuntimeError("CP11 Guardian import anchor drift")
s=s.replace(before,after,1)
before="""    public Kind kind(){return kind;}
}"""
after="""    public Kind kind(){return kind;}

    @Override
    public void appendHoverText(ItemStack stack,@Nullable Level world,
                                List<Component> tooltip,TooltipFlag flag){
        super.appendHoverText(stack,world,tooltip,flag);
        if(stack.hasTag()&&stack.getTag().getBoolean("cp11Soulbound"))
            tooltip.add(Component.translatable(
                "tooltip.arsmagicalegacy.guardian_soulbound"));
    }
}"""
if s.count(before)!=1:raise RuntimeError("CP11 guardian class footer changed")
p.write_text(s.replace(before,after,1),encoding="utf-8")
assets=root/"src/main/resources/assets/arsmagicalegacy"
for lang,label in (("en_us","Soulbound · kept on death"),
                   ("de_de","Seelengebunden · bleibt beim Tod erhalten")):
 p=assets/"lang"/(lang+".json")
 d=json.loads(p.read_text(encoding="utf-8"))
 d["tooltip.arsmagicalegacy.guardian_soulbound"]=label
 p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.207")!=1:raise RuntimeError("CP11 v2.08 needs v2.07")
props.write_text(s.replace("mod_version=1.5.0-restored.207",
                            "mod_version=1.5.0-restored.208"),encoding="utf-8")
print("CP11 v2.08 four Guardian Armor historically GOLD, Soulbound status tooltip in EN/DE, HUD Earth 16 icons still CP14; not compiled.")
