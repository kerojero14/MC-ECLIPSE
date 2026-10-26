#!/usr/bin/env python3
"""CP9.10 expanded vanilla and modded structure chest loot, additive to CP9.9."""
from pathlib import Path
import json, re, shutil, sys

root = Path(sys.argv[1]).resolve()
here = Path(__file__).resolve().parent
src = root / 'src/main/java/dev/mceclipse/weaponcaseloot'
res = root / 'src/main/resources'

def replace(path, old, new):
    text = path.read_text()
    if new in text:
        return
    if old not in text:
        raise SystemExit('CP9.10 patch mismatch: ' + str(path) + ' / ' + old[:50])
    path.write_text(text.replace(old,new,1))

for name in ('CrossModChestRules.java', 'CrossModChestModifier.java'):
    shutil.copyfile(here/name, src/name)

replace(src/'ModLootModifiers.java',
    '    private ModLootModifiers() {}',
    '    public static final RegistryObject<Codec<CrossModChestModifier>> CROSS_MOD_CHEST =\n'
    '        SERIALIZERS.register("cross_mod_chest", () -> CrossModChestModifier.CODEC);\n'
    '    private ModLootModifiers() {}')

f = src/'ModConfiguration.java'
fields = '''    public static final ForgeConfigSpec.BooleanValue ENABLE_MODDED_CHEST_LOOT;
    public static final ForgeConfigSpec.IntValue MODDED_CASE_PERCENT;
    public static final ForgeConfigSpec.IntValue MODDED_TIER3_BP;
    public static final ForgeConfigSpec.IntValue EXTRA_VANILLA_CASE_PERCENT;
    public static final ForgeConfigSpec.IntValue EXTRA_VANILLA_TIER3_BP;
    public static final ForgeConfigSpec.IntValue VANILLA_CASE_BOOST_PERCENT;
    public static final ForgeConfigSpec.IntValue TIER3_BOOST_MULTIPLIER;
'''
replace(f,'    public static final ForgeConfigSpec.BooleanValue ENABLE_CHEST_LOOT;\n',
          '    public static final ForgeConfigSpec.BooleanValue ENABLE_CHEST_LOOT;\n'+fields)

settings = '''        b.push("expanded_structure_loot");
        ENABLE_MODDED_CHEST_LOOT = b.comment("Add cases to recognizable chest loot tables from other mods.")
            .define("modded_chests_enabled", true);
        MODDED_CASE_PERCENT = b.comment("Original edition I-IV case chance in modded structure chests.")
            .defineInRange("modded_original_case_percent", 28, 0, 100);
        MODDED_TIER3_BP = b.comment("Tier III chance in modded structure chests. 180/10000 = 1.8 percent.")
            .defineInRange("modded_tier3_basis_points", 180, 0, 10000);
        EXTRA_VANILLA_CASE_PERCENT = b.comment("Original case chance in extra vanilla chest tables.")
            .defineInRange("other_vanilla_original_case_percent", 28, 0, 100);
        EXTRA_VANILLA_TIER3_BP = b.comment("Tier III chance in extra vanilla chest tables.")
            .defineInRange("other_vanilla_tier3_basis_points", 150, 0, 10000);
        VANILLA_CASE_BOOST_PERCENT = b.comment("Multiplier for original listed vanilla case rates, 200 = double.")
            .defineInRange("listed_original_case_multiplier_percent", 200, 0, 1000);
        TIER3_BOOST_MULTIPLIER = b.comment("Multiplier for existing 19 Tier III table rates: 15x default.")
            .defineInRange("listed_tier3_multiplier", 15, 0, 1000);
        b.pop();
'''
replace(f,'        b.push("chest_loot");\n',settings+'        b.push("chest_loot");\n')
replace(f,
    '    public static int tierThreeChance(TierThreeChestLootRules.Tier tier) { return TIER_THREE_CHEST_BASIS_POINTS[tier.ordinal()].get(); }',
    '    public static int tierThreeChance(TierThreeChestLootRules.Tier tier) {\n'
    '        return CrossModChestRules.boostedBasisPoints(TIER_THREE_CHEST_BASIS_POINTS[tier.ordinal()].get(), TIER3_BOOST_MULTIPLIER.get());\n'
    '    }')
replace(f,
    '    public static int chestChance(int chest) { return CHEST_CHANCES[chest].get(); }',
    '    public static int chestChance(int chest) {\n'
    '        if (chest == 6) return CHEST_CHANCES[chest].get(); // Starter case stays original rate\n'
    '        return CrossModChestRules.boostedPercent(CHEST_CHANCES[chest].get(), VANILLA_CASE_BOOST_PERCENT.get());\n'
    '    }')

global_index = res/'data/forge/loot_modifiers/global_loot_modifiers.json'
j = json.loads(global_index.read_text())
if 'weaponcaseloot:cross_mod_chest' not in j['entries']:
    j['entries'].append('weaponcaseloot:cross_mod_chest')
global_index.write_text(json.dumps(j, indent=2)+'\n')
(res/'data/weaponcaseloot/loot_modifiers/cross_mod_chest.json').write_text(
    json.dumps({'type':'weaponcaseloot:cross_mod_chest','conditions':[]},indent=2)+'\n')

props = root/'gradle.properties'
replace(props, 'mod_version=0.9.1-cp9_9', 'mod_version=0.9.2-cp9_10')
for f in (root/'scripts').glob('verify_cp*.py'):
    text=f.read_text()
    text=text.replace('0\\.9\\.[012]-cp9_[3-9]', '0\\.9\\.[012]-cp9_(?:[3-9]|10)')
    text=text.replace('0\\.9\\.[012]-cp9_[4-9]', '0\\.9\\.[012]-cp9_(?:[4-9]|10)')
    text=text.replace('0\\.9\\.[012]-cp9_[5-9]', '0\\.9\\.[012]-cp9_(?:[5-9]|10)')
    text=text.replace('0\\.9\\.[012]-cp9_[6-9]', '0\\.9\\.[012]-cp9_(?:[6-9]|10)')
    text=text.replace('len(entries)==30', 'len(entries)>=30')
    text=text.replace('len(set(entries))==30','len(set(entries))==len(entries)')
    text=text.replace('len(gl_index)==30 and len(set(gl_index))==30',
                      'len(gl_index)>=30 and len(set(gl_index))==len(gl_index)')
    text=text.replace('mod_version=0.9.0-cp9_7','mod_version=0.9.2-cp9_10')
    f.write_text(text)

jar_verify = root/'scripts/verify_built_jar.py'
replace(jar_verify,
    "      'dev/mceclipse/weaponcaseloot/TierThreeChestModifier.class',",
    "      'dev/mceclipse/weaponcaseloot/TierThreeChestModifier.class',\n"
    "      'dev/mceclipse/weaponcaseloot/CrossModChestModifier.class',\n"
    "      'dev/mceclipse/weaponcaseloot/CrossModChestRules.class',\n"
    "      'data/weaponcaseloot/loot_modifiers/cross_mod_chest.json',")
assert len(j['entries'])==31
print('Applied CP9.10: expanded, non-duplicating cross-mod chest loot; Forge 0.9.2-cp9_10')
