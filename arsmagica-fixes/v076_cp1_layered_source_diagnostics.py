#!/usr/bin/env python3
"""Print ALL source anchor mismatches against actual stacked Forge source.

The base source already contains a v0.36 restoration overlay. Later patches
must inspect the *layered* Java, never compare anchors to pristine upstream.
Read-only; this script does not modify the Java source.
"""
import ast,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v076_cp1_layered_source_diagnostics.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
file=Path(__file__).parent/"v070_inscription_table_crafting.py"
tree=ast.parse(file.read_text(encoding="utf-8"),filename=str(file))
variables={}
for node in tree.body:
    if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and isinstance(node.value,ast.Constant):
        variables[node.targets[0].id]=node.value.value
checked=0
for node in tree.body:
    if not isinstance(node,ast.Expr) or not isinstance(node.value,ast.Call):continue
    call=node.value
    if not isinstance(call.func,ast.Name) or call.func.id!="edit" or len(call.args)<3:continue
    target=call.args[0]
    path=(variables.get(target.id) if isinstance(target,ast.Name) else target.value)
    original=ast.literal_eval(call.args[1])
    java=(root/path).read_text(encoding="utf-8")
    count=java.count(original)
    checked+=1
    print(f"V070_ANCHOR_{checked:02d} {path} matches={count}",flush=True)
    if count==1:continue
    if path.startswith("network/"):
        print("NETWORK_PRE_V070_SOURCE_BEGIN",path)
        for i,line in enumerate(java.splitlines()):print(f"  {i+1:4} {line}")
        print("NETWORK_PRE_V070_SOURCE_END",path)
        continue
    first=original.strip().splitlines()[0].strip()
    words=[v.strip() for v in original.strip().splitlines()[:3] if v.strip()]
    all_lines=java.splitlines()
    pos=next((i for i,x in enumerate(all_lines) if first in x),None)
    if pos is None:
        pos=next((i for i,x in enumerate(all_lines) if any(v[:30] in x for v in words)),None)
    if pos is not None:
        lo=max(0,pos-4);hi=min(len(all_lines),pos+19)
        for idx in range(lo,hi):print(f"  {idx+1:4} {all_lines[idx]}",flush=True)
    else:print("  NO NEARBY LINE: "+first[:150],flush=True)
print(f"V070_LAYERED_SOURCE_DIAGNOSTIC complete; inspected {checked} source anchors",flush=True)
