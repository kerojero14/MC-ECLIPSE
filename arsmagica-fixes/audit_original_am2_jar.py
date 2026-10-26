#!/usr/bin/env python3
"""Reproducible metadata-only audit of a user-owned Ars Magica 2 JAR.

No Java decompilation, no extraction or redistribution of original assets.
Usage:
    python3 arsmagica-fixes/audit_original_am2_jar.py /path/to/ArsMagica2.jar
    python3 arsmagica-fixes/audit_original_am2_jar.py /path/to/ArsMagica2.jar --json manifest.json
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, is_zipfile

COMPONENTS = {
    "spell_components": "am2/spell/component/",
    "spell_shapes": "am2/spell/shape/",
    "spell_modifiers": "am2/spell/modifier/",
    "flicker_operators": "am2/blocks/tileentity/flickers/",
    "affinity_abilities": "am2/affinity/abilities/",
    "armor_imbuements": "am2/armor/infusions/",
    "boss_ai": "am2/bosses/ai/",
    "legacy_guis": "am2/gui/",
    "inventory_containers": "am2/container/",
    "blocks": "am2/blocks/",
    "items": "am2/items/",
    "entities": "am2/entity/",
}

def manifest(jar: Path):
    if not is_zipfile(jar):
        raise ValueError("Not a readable Java JAR/ZIP: "+str(jar))
    with ZipFile(jar) as archive:
        entries=archive.namelist()
        if "mcmod.info" not in entries or not any(p.startswith("am2/spell/") for p in entries):
            raise ValueError("The supplied archive is not the AM2 1.10.2 reference layout")
        classes=[p for p in entries if p.endswith(".class")]
        main=[p for p in classes if p.startswith("am2/") and "$" not in p]
        counted={}
        for name,prefix in COMPONENTS.items():
            direct=sorted(p[len(prefix):-6] for p in main
                if p.startswith(prefix) and "/" not in p[len(prefix):])
            # Direct classes are not necessarily distinct playable mechanics
            counted[name]={"count":len(direct),"classes":direct}
        resources=[p for p in entries if p.startswith("assets/arsmagica2/")]
        media=collections.Counter(Path(p).suffix.lower() for p in resources)
        return {
          "jar_name":jar.name,
          "sha256":hashlib.sha256(jar.read_bytes()).hexdigest(),
          "zip_entries":len(entries),
          "class_entries":len(classes),
          "am2_class_entries":sum(p.startswith("am2/") for p in classes),
          "am2_top_level_classes":len(main),
          "png_entries":sum(p.endswith(".png") for p in entries),
          "ogg_entries":sum(p.endswith(".ogg") for p in entries),
          "original_resources":dict(sorted(media.items())),
          "categories":counted,
          "coverage_warning":"Class or asset counts do not measure working mechanic parity. Renamed/rewritten classes are normal in Forge 1.20.1."
        }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar",type=Path,help="Original AM2 JAR owned by user")
    parser.add_argument("--json",type=Path,help="Write metadata-only JSON manifest")
    args=parser.parse_args()
    result=manifest(args.jar)
    if args.json:
        args.json.parent.mkdir(parents=True,exist_ok=True)
        args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"AM2 reference {result['jar_name']} SHA256 {result['sha256']}")
    print(f"Files={result['zip_entries']}; class files={result['class_entries']}; AM2 top-level classes={result['am2_top_level_classes']}; PNG={result['png_entries']}; OGG={result['ogg_entries']}")
    for group,entry in result["categories"].items():
        print(f"  {group}: {entry['count']}")
    print(result["coverage_warning"])

if __name__=="__main__":
    main()
