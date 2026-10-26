#!/usr/bin/env python3
"""Extract the ORIGINAL 1.10.2 AM2 getRecipe() contract, no guesswork.

python v081_original_jar_contract.py ORIGINAL_AM2_1.10.2.jar output.json

Run offline with JDK javap. Requires the exact original JAR supplied by
the project owner (SHA pinned below). Does not redistribute the JAR. The
complete historical recipe class inventory is 119; there are 116 nonempty
arrays, ScrambleSynapses empty, MissingShape/Modifier null.
Historical vanilla SRG names are resolved using the bundled mapping file.
This audit does NOT mark a recipe as working unless the actual server
checks it; the report is reference material for CP3 recipe restoration.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,re,subprocess,hashlib,json,zipfile
SHA="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
def parse_int(op):
    m=re.search(r'\biconst_(\d+)\b',op)
    if m:return int(m[1])
    m=re.search(r'\b(?:bipush|sipush)\s+(\d+)',op)
    return int(m[1]) if m else None
def inspect(jar,klass,mapping):
    p=subprocess.run(["javap","-p","-c","-classpath",str(jar),klass],
                     capture_output=True,text=True,timeout=30)
    if p.returncode:raise RuntimeError(klass+" javap failed "+p.stderr[:180])
    pattern=r'public java\.lang\.Object\[\] getRecipe\(\);\s*Code:\n(.*?)(?:\n\s*public |\n\s*protected |\n\s*private |\n\})'
    m=re.search(pattern,p.stdout,re.S)
    if not m:raise RuntimeError(klass+" original getRecipe missing")
    code=m[1];ops=[]
    for row in code.splitlines():
        im=re.match(r'^\s*(\d+):\s+(.*?)(?:\s+//\s+(.*))?$',row)
        if im:ops.append((im[2].strip(),im[3] or ""))
    count=None
    for i,(op,c) in enumerate(ops):
        if op.startswith("anewarray") and "java/lang/Object" in c:
            count=parse_int(ops[i-1][0]);break
    fields=[]
    for op,c in ops:
        if not op.startswith("getstatic"):continue
        f=re.search(r'net/minecraft/init/(Items|Blocks)\.(field_\d+_[A-Za-z0-9]+)',c)
        if f:
            family="items" if f[1]=="Items" else "blocks"
            fields.append({"kind":family[:-1],"srg":f[2],
                           "vanillaID":mapping.get(family,{}).get(f[2])})
        elif "EnumDyeColor." in c:
            fields.append({"kind":"rune-color","name":c.split("EnumDyeColor.")[1].split(":")[0]})
        elif "am2/api/affinity/Affinity." in c:
            fields.append({"kind":"affinity","name":c.split("Affinity.")[1].split(":")[0]})
        elif "am2/defs/" in c:
            fields.append({"kind":"historical-AM2-item-or-block","name":c.split(":")[0]})
        elif "PotionTypes." in c:
            fields.append({"kind":"historical-potion-type","name":c.split(":")[0]})
    return {"class":klass,"recipeStepCount":count,"referencedLegacyIngredients":fields,
            "originalRecipeBytecodeSHA256":hashlib.sha256(code.encode()).hexdigest()}
def main():
    if len(sys.argv)!=3:raise SystemExit(__doc__)
    original=Path(sys.argv[1]);out=Path(sys.argv[2])
    sha=hashlib.sha256(original.read_bytes()).hexdigest()
    if sha!=SHA:raise SystemExit("Wrong AM2 JAR: expected "+SHA+", got "+sha)
    mappings=json.loads((Path(__file__).parent/"legacy_vanilla_srg_items_blocks.json").read_text())
    with zipfile.ZipFile(original) as z:
        classes=[x[:-6].replace("/",".") for x in z.namelist()
                 if re.fullmatch(r"am2/spell/(component|shape|modifier)/[^/$]+\.class",x)]
    with ThreadPoolExecutor(max_workers=12) as ex:
        result=list(ex.map(lambda n:inspect(original,n,mappings),classes))
    counts={"historicalClasses":len(result),
            "nonempty":sum((r["recipeStepCount"] or 0)>0 for r in result),
            "empty":sum(r["recipeStepCount"]==0 for r in result),
            "sentinelNull":sum(r["recipeStepCount"] is None for r in result)}
    if tuple(counts.values())!=(119,116,1,2):
        raise RuntimeError("Original binary recipe inventory mismatch: "+str(counts))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps({"originalJarSha256":SHA,"counts":counts,
        "referenceOnly":True,"recipes":sorted(result,key=lambda x:x["class"])},
        indent=2)+"\n",encoding="utf-8")
    print("PASS original 119/116/1/2 spell part binary contract",out)
if __name__=="__main__":main()
