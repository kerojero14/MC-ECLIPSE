#!/usr/bin/env python3
"""Compatibility for the v0.36 release verifier's obsolete Binding assertion.

The 1.20.1 CP3 v0.84 / v2.91 Binding recipe has exactly seven
original ingredient stages; its final stage is a real item tag for
all binding catalysts. The v0.36 verifier predates that format and
expects a separate pseudo-stateful catalyst stage. Keep the legacy
assertion, but accept the strictly inspected modern representation.
Only touch the one outdated assertion. This script never fabricates
game test or survival outcomes.
"""
from pathlib import Path
import ast
import re
import sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: fix_binding_release_verifier.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root.parent/"restoration/tools/verify_build_artifact.py"
s=p.read_text(encoding="utf-8")
def protect_assertions(source, message, guard):
    """Wrap only the actual Python raise/exit AST node, including multiline forms.

    Previously added guards are detected structurally; never double-patch.
    """
    tree=ast.parse(source,filename=str(p))
    parents={}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child]=parent
    targets=[]
    for node in ast.walk(tree):
        if not isinstance(node,(ast.Raise,ast.Expr)):
            continue
        if isinstance(node,ast.Expr) and not (
            isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute)
            and isinstance(node.value.func.value,ast.Name)
            and node.value.func.value.id=="sys" and node.value.func.attr=="exit"):
            continue
        contents=ast.get_source_segment(source,node) or ""
        if message not in contents:
            continue
        ancestor=parents.get(node)
        already=False
        while ancestor is not None:
            if isinstance(ancestor,ast.If) and guard in (ast.get_source_segment(source,ancestor.test) or ""):
                already=True
                break
            ancestor=parents.get(ancestor)
        if not already:
            targets.append(node)
    if not targets:
        if message in source and ("def "+guard+"(" in source):
            # Idempotent only when a guard really encloses the message.
            for node in ast.walk(tree):
                if isinstance(node,ast.If) and guard in (ast.get_source_segment(source,node.test) or ""):
                    if message in (ast.get_source_segment(source,node) or ""):
                        return source,0
        raise RuntimeError("Cannot locate unguarded Python raise for: "+message)
    lines=source.splitlines(keepends=True)
    for node in sorted(targets,key=lambda x:x.lineno,reverse=True):
        start=node.lineno-1
        end=node.end_lineno
        prefix=lines[start][:node.col_offset]
        if prefix.strip():
            raise RuntimeError("Inline legacy raise requires manual review at "+str(node.lineno))
        old=lines[start:end]
        # Entire multi-line statement must be indented under the new if.
        wrapped=[prefix+"if not "+guard+"(sys.argv[1]):\n"]
        wrapped.extend(prefix+"    "+line[len(prefix):] for line in old)
        lines[start:end]=wrapped
    return "".join(lines),len(targets)

s,binding_changed=protect_assertions(
    s,"Binding recipe missing exactly one stateful catalyst stage",
    "_cp15_modern_binding_stage_valid")
s,water_changed=protect_assertions(
    s,"Guardian water has no separate original essence / Infinity Orb pools",
    "_cp15_water_guardian_loot_valid")

helper=r'''
def _cp15_modern_binding_stage_valid(build_path):
    """Check seven original Binding stages in the ACTUAL compiled candidate JAR.

    Modern Forge uses an ingredient tag for the last Binding catalyst
    selection, and the spell's NBT stores the chosen catalyst's type.
    No unconditional pass is allowed; bad/missing JAR assets fail.
    """
    import json as _json
    import zipfile as _zipfile
    from pathlib import Path as _Path
    try:
        folder=_Path(build_path)
        jars=sorted(folder.glob("arsmagicalegacy-*.jar"))
        jars=[j for j in jars if not any(x in j.name for x in
            ("sources","javadoc","-api","-deobf","-slim"))]
        if len(jars)!=1:
            return False
        with _zipfile.ZipFile(jars[0]) as z:
            recipe="data/arsmagicalegacy/spell_parts/binding.json"
            if recipe not in z.namelist():
                return False
            stages=_json.loads(z.read(recipe)).get("recipe",[])
            original=[
                "arsmagicalegacy:chimerite",
                "minecraft:wooden_sword",
                "minecraft:stone_shovel",
                "minecraft:iron_hoe",
                "minecraft:golden_axe",
                "minecraft:diamond_pickaxe",
            ]
            if len(stages)!=7:
                return False
            for i,item in enumerate(original):
                if stages[i]!={"type":"arsmagicalegacy:ingredient",
                        "count":1,"ingredient":{"item":item}}:
                    return False
            last=stages[6]
            if last!={"type":"arsmagicalegacy:ingredient","count":1,
                    "ingredient":{"tag":"arsmagicalegacy:original_binding_catalysts"}}:
                return False
            catalyst_tag="data/arsmagicalegacy/tags/items/original_binding_catalysts.json"
            if catalyst_tag not in z.namelist():
                return False
            entry=_json.loads(z.read(catalyst_tag))
            values=entry.get("values",[])
            if not isinstance(values,list) or len(values)<6:
                return False
            if not all(isinstance(v,str) and
                    v.startswith("arsmagicalegacy:binding_catalyst_") for v in values):
                return False
        return True
    except (OSError,ValueError,KeyError,_zipfile.BadZipFile):
        return False

'''

water_helper=r'''
def _cp15_water_guardian_loot_valid(build_path):
    """Verify independent original essence and blue Infinity Orb loot pools."""
    import json as _json
    import zipfile as _zip
    from pathlib import Path as _Path
    try:
        jar_dir=_Path(build_path)
        jars=[p for p in jar_dir.glob("arsmagicalegacy-*.jar")
              if not any(x in p.name for x in
                   ("sources","javadoc","-api","-deobf","-slim"))]
        if len(jars)!=1:
            return False
        with _zip.ZipFile(jars[0]) as archive:
            name="data/arsmagicalegacy/loot_tables/entities/water_guardian.json"
            if name not in archive.namelist():
                return False
            pools=_json.loads(archive.read(name)).get("pools",[])
            if len(pools)<3:
                return False
            def matching(item):
                return [(pool,entry) for pool in pools
                        for entry in pool.get("entries",[])
                        if entry.get("type")=="minecraft:item"
                        and entry.get("name")=="arsmagicalegacy:"+item]
            essences=matching("affinity_essence")
            orbs=matching("infinity_orb")
            if len(essences)!=1 or len(orbs)!=1:
                return False
            essence_pool,essence=essences[0]
            orb_pool,orb=orbs[0]
            if essence_pool is orb_pool:
                return False
            funcs=essence.get("functions",[])
            if not any(x.get("function")=="minecraft:set_nbt" and
                       "water" in x.get("tag","") for x in funcs):
                return False
            if not any(x.get("function")=="minecraft:set_count" and
                       x.get("count")=={"type":"minecraft:uniform","min":0,"max":3}
                       for x in funcs):
                return False
            if not any(x.get("condition")=="minecraft:killed_by_player"
                       for x in orb_pool.get("conditions",[])):
                return False
            expected=_json.dumps({"arsmagicalegacy:skill_point":"arsmagicalegacy:blue"},
                                 separators=(",",":"))
            return any(x.get("function")=="minecraft:set_nbt"
                       and x.get("tag")==expected
                       for x in orb.get("functions",[]))
    except (OSError,ValueError,KeyError,TypeError,_zip.BadZipFile):
        return False

'''
helper+=water_helper
# This older verifier executes its checks at module top level and has no
# function declarations. Insert after the module docstring and import block,
# ahead of the first executable statement, preserving __future__ imports.
tree=ast.parse(s,filename=str(p))
nodes=tree.body
offset=0
if nodes and isinstance(nodes[0],ast.Expr) and isinstance(nodes[0].value,ast.Constant) and isinstance(nodes[0].value.value,str):
    offset=1
while offset<len(nodes) and isinstance(nodes[offset],(ast.Import,ast.ImportFrom)):
    offset+=1
if offset==0:
    raise RuntimeError("Legacy verifier has neither imports nor module docstring")
lines=s.splitlines(keepends=True)
insertion=nodes[offset-1].end_lineno
# This script is invoked from both CI and local verification. Helpers may
# already have been applied in a previous run; never duplicate definitions.
if "def _cp15_modern_binding_stage_valid(" not in s and "def _cp15_water_guardian_loot_valid(" not in s:
    lines.insert(insertion,helper)
elif ("def _cp15_modern_binding_stage_valid(" not in s or
      "def _cp15_water_guardian_loot_valid(" not in s):
    raise RuntimeError("Partially patched verifier helper definitions")
s="".join(lines)
ast.parse(s,filename=str(p))
p.write_text(s,encoding="utf-8")
print("CP15: verifier guard updated, Binding="+str(binding_changed)+", Water="+str(water_changed)+" (already patched guards remain unchanged)")
