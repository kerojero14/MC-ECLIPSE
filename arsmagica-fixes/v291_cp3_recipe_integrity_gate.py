#!/usr/bin/env python3
"""Paket 2 CP3 v2.91: prove original recipe tail script stays Python-valid,
and check high-risk historical altar stages against the FINAL generated data.
This is source audit only. Do not claim 116 runtime recipes tested.
"""
import ast,json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v291_cp3_recipe_integrity_gate.py upstream")
root=Path(sys.argv[1])
src=Path(__file__).resolve().parent/"v084_cp3_final_original_arrays.py"
code=src.read_text(encoding="utf-8")
ast.parse(code,filename=str(src))
if code.count('print("PASS v0.84: last 8 getRecipe arrays mapped;')!=1 or "\n,registryText)\n" in code:
 raise RuntimeError("CP3 v0.84 double/truncated script regression")
parts=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
r=lambda n:json.loads((parts/(n+".json")).read_text(encoding="utf-8"))["recipe"]
check={}
def one(name,index,id):
 stage=r(name)[index]
 check[name+":"+str(index)+":"+id]=(stage.get("type")=="arsmagicalegacy:ingredient"
  and stage.get("count")==1 and stage.get("ingredient",{}).get("item")==id)
for n,seq in {
 "daylight":["arsmagicalegacy:sunstone","minecraft:clock","arsmagicalegacy:pure_essence_core"],
 "moonrise":["arsmagicalegacy:moonstone","minecraft:clock","arsmagicalegacy:pure_essence_core"],
 "dismembering":["arsmagicalegacy:base_essence_core","minecraft:wither_skeleton_skull","minecraft:bone"],
 "prosperity":["minecraft:gold_ingot","arsmagicalegacy:base_essence_core","minecraft:gold_ingot"],
}.items():
 check[n+"_stage_count"]=len(r(n))==len(seq)
 if len(r(n))==len(seq):
  for i,id in enumerate(seq):one(n,i,id)
check["nausea_original_end_portal_only"]=(len(r("nausea"))==1
 and r("nausea")[0].get("ingredient",{}).get("item")==
 "arsmagicalegacy:original_end_portal_block_reagent")
check["portal_reagent_has_no_vanilla_crafting_recipe"]=not(
 root/"src/main/generated/data/arsmagicalegacy/recipes/original_end_portal_block_reagent.json").exists()
check["summon_six_original_stages"]=len(r("summon"))==6
if len(r("summon"))==6:
 check["summon_requires_full_phylactery"]=r("summon")[4].get("type")=="arsmagicalegacy:phylactery" and r("summon")[4].get("full") is True
 check["summon_requires_1500_dark_etherium"]=r("summon")[5].get("type")=="arsmagicalegacy:etherium" and r("summon")[5].get("amount")==1500 and r("summon")[5].get("types")==["DARK"]
check["charm_three_original_stages"]=len(r("charm"))==3
if len(r("charm"))==3:
 check["charm_requires_empty_phylactery"]=r("charm")[2].get("type")=="arsmagicalegacy:phylactery" and r("charm")[2].get("full") is False
check["binding_seven_original_stages"]=len(r("binding"))==7
if len(r("binding"))==7:
 check["binding_reagent_tag"]=r("binding")[-1].get("ingredient",{}).get("tag")=="arsmagicalegacy:original_binding_catalysts"
check["recorded_original_recipe_inventory"]=(root/"cp3_v084_historical_final_evidence.json").is_file()
doc={"checkpoint":"CP3 v2.91 source gate","checks":check,
 "historical116RecipeArraysMappedInEarlierCP3":True,
 "java17ForgeBuildConfirmed":False,"gameTestsExecuted":0,
 "multiplayerSurvivalPassed":False}
(root/"cp3_v291_recipe_integrity_evidence.json").write_text(
 json.dumps(doc,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
bad=[k for k,v in check.items() if not v]
if bad:raise RuntimeError("CP3 final historical stages failed: "+", ".join(bad))
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.290")!=1:raise RuntimeError("CP3 v2.91 after Paket 1 v2.90")
props.write_text(v.replace("mod_version=1.5.0-restored.290","mod_version=1.5.0-restored.291",1),encoding="utf-8")
print("CP3 v2.91: original 8 historical special recipes audited, v084 Python syntax corrected; no Forge tests run")
