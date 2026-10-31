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
needle="Binding recipe missing exactly one stateful catalyst stage"
matching=[line for line in s.splitlines(keepends=True) if needle in line]
if len(matching)!=1:
    raise RuntimeError("Cannot find exactly one obsolete Binding verifier assertion")
line=matching[0]
if not re.search(r'\braise\s+(?:SystemExit|RuntimeError|ValueError)\s*\(|\bsys\.exit\s*\(',line):
    raise RuntimeError("Legacy Binding assertion has an unexpected form: "+line.strip())
indent=line[:len(line)-len(line.lstrip())]
new=(indent+"if not _cp15_modern_binding_stage_valid(sys.argv[1]):\n"
    +indent+"    "+line.lstrip())
if s.count(line)!=1:
    raise RuntimeError("Legacy verifier assertion line not unique")
s=s.replace(line,new,1)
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
lines.insert(insertion,helper)
s="".join(lines)
ast.parse(s,filename=str(p))
p.write_text(s,encoding="utf-8")
print("CP15: legacy Binding verifier now additionally accepts strictly checked seven-stage tag recipe in compiled JAR")
