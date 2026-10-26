#!/usr/bin/env python3
"""CP3 v0.84: close original 1.10.2 getRecipe bytecode *inventory* audit.

Do not conflate the complete audit with survival completion. Minecraft 1.10.2
Nauseate literally requires Blocks.END_PORTAL (no obtainable item). The
unobtainable marker registered below preserves that impossible survival gate,
not a freely craftable stand-in. The genuine Essence Cores need their machine
progression and therefore intentionally have NO new vanilla crafting recipe.

Original JAR SHA256:
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006

Original ordered arrays (getRecipe() javap):
Charm rune RED, LIFE essence, empty Phylactery (meta0)
Daylight Sunstone, Clock, Essence Core meta2 PURE
Moonrise Moonstone, Clock, Essence Core meta2 PURE
Nauseate Blocks.END_PORTAL -- no obtainable BlockItem in 1.10.2 either
Summon Chimerite, Purified Vinteum, Cerublossom, Mob Focus, filled
       Phylactery (meta3), E:DARK 1500
Dismembering Essence Core meta0 BASE, Wither Skeleton Skull meta1, Bone
Prosperity Gold Ingot, Essence Core meta0 BASE, Gold Ingot
Binding Chimerite, Wooden Sword, Stone Shovel, Iron Hoe, Golden Axe,
        Diamond Pickaxe, Binding Catalyst wildcard metadata 32767
"""
from pathlib import Path
import json,re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v084_cp3_final_original_arrays.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
resources=root/"src/main/generated/data/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
java=src/"common/init/AMItems.java"
s=java.read_text(encoding="utf-8")
anchor='    RegistryObject<Item>                         VINTEUM_DUST                     = registerItem64("vinteum_dust");'
# v0.83 inserts five focus lines directly after the base source anchor.
if s.count(anchor)!=1:raise RuntimeError("CP3 core materials registry anchor drift")
newItems=("base_essence_core","pure_essence_core","original_end_portal_block_reagent")
for name in newItems:
    if re.search(r'registerItem64\("'+name+r'"\)',s):
        raise RuntimeError("CP3 registry item already exists "+name)
registered='\n'.join('    RegistryObject<Item> '+name.upper()+' = registerItem64("'+name+'");'
                     for name in newItems)
java.write_text(s.replace(anchor,anchor+"\n"+registered,1),encoding="utf-8")

# Original PhylacterySpellIngredient already implements exact empty/full
# NBT predicates and altar capture from the v0.36/v0.40 source. Never
# weaken it to a generic ingredient that accepts empty phylacteries for Summon.
phylactery=src/"common/spell/PhylacterySpellIngredient.java"
phy_source=phylactery.read_text(encoding="utf-8")
if "CrystalPhylacteryItem.isFull" not in phy_source and "isFull(stack)" not in phy_source:
    raise RuntimeError("Original filled/empty Phylactery guard missing")
fields=re.findall(r'\.fieldOf\("([^"]+)"\)',phy_source)
if "full" not in fields:raise RuntimeError("Phylactery Codec missing full property")
count_key=next((x for x in ("amount","count") if x in fields),None)
if count_key is None:raise RuntimeError("Phylactery Codec missing amount/count field")
ingredients_source=(src/"common/init/AMSpellIngredientTypes.java").read_text(encoding="utf-8")
if "phylactery" not in ingredients_source.lower():
    raise RuntimeError("Phylactery SpellIngredientType not registered")
def phylactery_stage(full):
    return {"type":"arsmagicalegacy:phylactery",count_key:1,"full":full}
def item(x):return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":x}}
def tag(x):return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":"arsmagicalegacy:"+x}}
def life():
    nbt=json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:life"},separators=(",",":"))
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{
        "type":"forge:nbt","count":1,"item":"arsmagicalegacy:affinity_essence","nbt":nbt}}
def power():
    return {"type":"arsmagicalegacy:etherium","amount":1500,"types":["DARK"]}
a="arsmagicalegacy:"
m="minecraft:"
historical={
 "charm":[item(a+"red_rune"),life(),phylactery_stage(False)],
 "daylight":[item(a+"sunstone"),item(m+"clock"),item(a+"pure_essence_core")],
 "moonrise":[item(a+"moonstone"),item(m+"clock"),item(a+"pure_essence_core")],
 "nausea":[item(a+"original_end_portal_block_reagent")],
 "summon":[item(a+"chimerite"),item(a+"purified_vinteum_dust"),
           item(a+"cerublossom"),item(a+"monster_focus"),
           phylactery_stage(True),power()],
 "dismembering":[item(a+"base_essence_core"),item(m+"wither_skeleton_skull"),item(m+"bone")],
 "prosperity":[item(m+"gold_ingot"),item(a+"base_essence_core"),item(m+"gold_ingot")],
 "binding":[item(a+"chimerite"),item(m+"wooden_sword"),item(m+"stone_shovel"),
            item(m+"iron_hoe"),item(m+"golden_axe"),item(m+"diamond_pickaxe"),
            tag("original_binding_catalysts")],
}
binding=src/"common/spell/shape/Binding.java"
if not binding.is_file():raise RuntimeError("Original Binding shape/behavior not installed")
# Older v0.36 overlays sometimes ported the shape without registering its
# Spell-Part id. Add the missing entry only if it does not already exist.
registry=src/"common/init/AMSpellParts.java"
registryText=registry.read_text(encoding="utf-8")
if not re.search(r'SPELL_PARTS\.register\("binding"',registryText):
    importLine="import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.Beam;"
    if "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.Binding;" not in registryText:
        if registryText.count(importLine)!=1:
            raise RuntimeError("Cannot insert original Binding import safely")
        registryText=registryText.replace(importLine,
            "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.Binding;\n"+importLine,1)
    match=re.search(r'(?m)^    RegistryObject<AoE>[^\n]*$',registryText)
    if not match:raise RuntimeError("Cannot insert original Binding Spell-Part registration safely")
    line='    RegistryObject<Binding> BINDING = SPELL_PARTS.register("binding", Binding::new);'
    registryText=registryText[:match.end()]+"\n"+line+registryText[match.end():]
    registry.write_text(registryText,encoding="utf-8")
for term in ("BINDING_CATALYST_SWORD","BINDING_CATALYST_PICKAXE",
             "BINDING_CATALYST_AXE","BINDING_CATALYST_SHOVEL",
             "BINDING_CATALYST_HOE","BINDING_CATALYST_BOW"):
    if term not in s:raise RuntimeError("Missing registered original catalyst "+term)
tagfile=resources/"tags/items/original_binding_catalysts.json"
if tagfile.exists():raise RuntimeError("Original catalyst tag collision")
tagfile.parent.mkdir(parents=True,exist_ok=True)
tagfile.write_text(json.dumps({"replace":False,"values":[
    a+"binding_catalyst_"+type for type in (
    "sword","pickaxe","axe","shovel","hoe","bow","shield")]},indent=2)+"\n",encoding="utf-8")
folder=resources/"spell_parts"
preflight={}
for name,recipe in historical.items():
    f=folder/(name+".json")
    if not f.exists():
        # Binding's v0.36 overlay may only create its Java registry. Its
        # data gets added solely after checking that registered Binding
        # appears in AMSpellParts, never an orphan JSON.
        if name!="binding":raise RuntimeError("Missing historical spell resource "+name)
        parts=(src/"common/init/AMSpellParts.java").read_text(encoding="utf-8")
        if not re.search(r'SPELL_PARTS\.register\("binding"',parts):
            raise RuntimeError("Binding shape not registered, do not create orphan recipe")
        raw={"affinities":{},"manaCost":0.0,"reagents":[],"recipe":[]}
    else:
        raw=json.loads(f.read_text(encoding="utf-8"))
    if not isinstance(raw.get("recipe"),list) or "reagents" not in raw:
        raise RuntimeError("Malformed existing original recipe "+name)
    preflight[name]=(f,raw)
audit=[]
for name,recipe in historical.items():
    f,data=preflight[name];prev=data["recipe"]
    data["recipe"]=recipe
    f.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    audit.append({"part":name,"stages":len(recipe),"changed":prev!=recipe,
                  "exactOriginalItemIdentity":name!="nausea"})
# Essence Cores have no fabricated vanilla recipes; follow later machine
# progression. The portal reagent intentionally stays unobtainable.
for itemname,display in (
 ("base_essence_core","Base Essence Core"),
 ("pure_essence_core","Pure Essence Core"),
 ("original_end_portal_block_reagent","Unobtainable End Portal Block (Historical)")):
    model=assets/"models/item"/(itemname+".json")
    if model.exists():raise RuntimeError("Original core item model collision "+itemname)
    model.parent.mkdir(parents=True,exist_ok=True)
    texture=("minecraft:item/ender_eye" if itemname=="original_end_portal_block_reagent"
             else a+"item/"+itemname)
    model.write_text(json.dumps({"parent":"minecraft:item/generated",
              "textures":{"layer0":texture}},indent=2)+"\n")
    for lang,label in (("en_us",display),("de_de",display)):
        f=assets/"lang"/(lang+".json")
        obj=json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k="item.arsmagicalegacy."+itemname
        if k in obj:raise RuntimeError("Original core translation collision "+k)
        obj[k]=label
        f.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
(root/"cp3_v084_historical_final_evidence.json").write_text(json.dumps({
 "jarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
 "historicalClassesCovered":8,
 "actualItemParity":7,
 "survivalUnobtainableOriginal":"am2.spell.component.Nauseate: Blocks.END_PORTAL",
 "portalPreservedAsNoncraftableRegistrySentinel":True,
 "essenceCoreMachineCraftingStillMissing":True,
 "gameplayReleaseAcceptance":False,
 "entries":audit
},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.83")!=1:
    raise RuntimeError("CP3 v0.84 requires focus/CP4 1.5.0-restored.83")
props.write_text(s.replace("mod_version=1.5.0-restored.83","mod_version=1.5.0-restored.84"),encoding="utf-8")
print("PASS v0.84: last 8 getRecipe arrays mapped; 7 physical ingredient parallels, Nauseate original impossible END_PORTAL surrogate explicitly documented")
,registryText)
    if not match:raise RuntimeError("Cannot insert original Binding Spell-Part registration safely")
    line='    RegistryObject<Binding> BINDING = SPELL_PARTS.register("binding", Binding::new);'
    registryText=registryText[:match.end()]+"\n"+line+registryText[match.end():]
    registry.write_text(registryText,encoding="utf-8")
for term in ("BINDING_CATALYST_SWORD","BINDING_CATALYST_PICKAXE",
             "BINDING_CATALYST_AXE","BINDING_CATALYST_SHOVEL",
             "BINDING_CATALYST_HOE","BINDING_CATALYST_BOW"):
    if term not in s:raise RuntimeError("Missing registered original catalyst "+term)
tagfile=resources/"tags/items/original_binding_catalysts.json"
if tagfile.exists():raise RuntimeError("Original catalyst tag collision")
tagfile.parent.mkdir(parents=True,exist_ok=True)
tagfile.write_text(json.dumps({"replace":False,"values":[
    a+"binding_catalyst_"+type for type in (
    "sword","pickaxe","axe","shovel","hoe","bow","shield")]},indent=2)+"\n",encoding="utf-8")
folder=resources/"spell_parts"
preflight={}
for name,recipe in historical.items():
    f=folder/(name+".json")
    if not f.exists():
        # Binding's v0.36 overlay may only create its Java registry. Its
        # data gets added solely after checking that registered Binding
        # appears in AMSpellParts, never an orphan JSON.
        if name!="binding":raise RuntimeError("Missing historical spell resource "+name)
        parts=(src/"common/init/AMSpellParts.java").read_text(encoding="utf-8")
        if not re.search(r'SPELL_PARTS\.register\("binding"',parts):
            raise RuntimeError("Binding shape not registered, do not create orphan recipe")
        raw={"affinities":{},"manaCost":0.0,"reagents":[],"recipe":[]}
    else:
        raw=json.loads(f.read_text(encoding="utf-8"))
    if not isinstance(raw.get("recipe"),list) or "reagents" not in raw:
        raise RuntimeError("Malformed existing original recipe "+name)
    preflight[name]=(f,raw)
audit=[]
for name,recipe in historical.items():
    f,data=preflight[name];prev=data["recipe"]
    data["recipe"]=recipe
    f.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    audit.append({"part":name,"stages":len(recipe),"changed":prev!=recipe,
                  "exactOriginalItemIdentity":name!="nausea"})
# Essence Cores have no fabricated vanilla recipes; follow later machine
# progression. The portal reagent intentionally stays unobtainable.
for itemname,display in (
 ("base_essence_core","Base Essence Core"),
 ("pure_essence_core","Pure Essence Core"),
 ("original_end_portal_block_reagent","Unobtainable End Portal Block (Historical)")):
    model=assets/"models/item"/(itemname+".json")
    if model.exists():raise RuntimeError("Original core item model collision "+itemname)
    model.parent.mkdir(parents=True,exist_ok=True)
    texture=("minecraft:item/ender_eye" if itemname=="original_end_portal_block_reagent"
             else a+"item/"+itemname)
    model.write_text(json.dumps({"parent":"minecraft:item/generated",
              "textures":{"layer0":texture}},indent=2)+"\n")
    for lang,label in (("en_us",display),("de_de",display)):
        f=assets/"lang"/(lang+".json")
        obj=json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        k="item.arsmagicalegacy."+itemname
        if k in obj:raise RuntimeError("Original core translation collision "+k)
        obj[k]=label
        f.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
(root/"cp3_v084_historical_final_evidence.json").write_text(json.dumps({
 "jarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
 "historicalClassesCovered":8,
 "actualItemParity":7,
 "survivalUnobtainableOriginal":"am2.spell.component.Nauseate: Blocks.END_PORTAL",
 "portalPreservedAsNoncraftableRegistrySentinel":True,
 "essenceCoreMachineCraftingStillMissing":True,
 "gameplayReleaseAcceptance":False,
 "entries":audit
},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.83")!=1:
    raise RuntimeError("CP3 v0.84 requires focus/CP4 1.5.0-restored.83")
props.write_text(s.replace("mod_version=1.5.0-restored.83","mod_version=1.5.0-restored.84"),encoding="utf-8")
print("PASS v0.84: last 8 getRecipe arrays mapped; 7 physical ingredient parallels, Nauseate original impossible END_PORTAL surrogate explicitly documented")
