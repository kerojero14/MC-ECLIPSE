#!/usr/bin/env python3
"""CP1 audit: verify original Ars Magica 2 class/asset contract against the restored source.
Usage: python arsmagica-fixes/audit_cp1_original.py ORIGINAL.jar [UPSTREAM_SOURCE]
Exit nonzero when the reference JAR is incompatible or source entry points are missing.
Does NOT pretend that class presence proves playable crafting.
"""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ORIGINAL_SHA256 = "0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
REFERENCE = {
    "Oculus and inscription": [
        "am2/blocks/BlockInscriptionTable.class",
        "am2/blocks/tileentity/TileEntityInscriptionTable.class",
        "am2/gui/GuiInscriptionTable.class",
        "am2/container/ContainerInscriptionTable.class",
        "am2/container/slot/SlotInscriptionTable.class",
    ],
    "Written recipe and lectern": [
        "am2/blocks/BlockLectern.class",
        "am2/blocks/tileentity/TileEntityLectern.class",
    ],
    "Crafting altar": [
        "am2/blocks/BlockCraftingAltar.class",
        "am2/blocks/tileentity/TileEntityCraftingAltar.class",
        "am2/api/CraftingAltarMaterials.class",
        "assets/arsmagica2/sounds/misc/craftingaltar/create_spell.ogg",
        "assets/arsmagica2/sounds/misc/craftingaltar/component_added.ogg",
    ],
    "Etherium infrastructure": [
        "am2/power/PowerNodeRegistry.class",
        "am2/power/PowerNodePathfinder.class",
        "am2/api/power/IPowerNode.class",
    ],
}
SOURCE_CONTRACT = {
    "written recipe item": (
        "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/item/SpellRecipeItem.java",
        ["placeInLectern(", "getSpellHelper().getSpell("],
    ),
}
def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    jar = Path(sys.argv[1])
    digest = hashlib.sha256(jar.read_bytes()).hexdigest()
    if digest != ORIGINAL_SHA256:
        raise SystemExit(f"ERROR: Unexpected original JAR SHA-256 {digest}; expected {ORIGINAL_SHA256}")
    with zipfile.ZipFile(jar) as archive:
        names = set(archive.namelist())
    sections = {
        title: {"present": [p for p in paths if p in names],
                "missing": [p for p in paths if p not in names]}
        for title, paths in REFERENCE.items()
    }
    source = {}
    if len(sys.argv) == 3:
        root = Path(sys.argv[2])
        for name, (relative, markers) in SOURCE_CONTRACT.items():
            f = root / relative
            text = f.read_text(encoding="utf8") if f.exists() else ""
            source[name] = {"file": relative, "exists": f.is_file(),
                            "markers_found": [s for s in markers if s in text],
                            "markers_missing": [s for s in markers if s not in text]}
    report = {
        "original_sha256": digest,
        "reference": sections,
        "restored_source": source,
        "mandatory_playtests_NOT_verified": [
            "Unlock initial shape/component using Oculus in survival",
            "Compose and persist recipe in Inscription Table",
            "Place recipe in Lectern and verify Altar structure tiers",
            "Reject wrong ingredient, accept exact reagent order",
            "Supply real Etherium and confirm measured consumption",
            "Produce valid castable spell item, then cast with mana cost",
            "Save/reload during crafting and retest with second player",
        ],
    }
    print(json.dumps(report, indent=2))
    if any(v["missing"] for v in sections.values()) or any(v["markers_missing"] for v in source.values()):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
