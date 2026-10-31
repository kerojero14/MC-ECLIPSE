#!/usr/bin/env python3
"""CP15 release preflight for Ars Magica 1.20.1.

Runs OFFLINE on a normal checkout. Checks the entire CI script inventory
and Python syntax before downloading Forge or building. With --jar, checks
the actual compiled Forge JAR. --require-original-assets additionally
requires the verified user's 1.10.2 JAR and checks all 110 original OGG
bytes in the compiled mod JAR. Never marks GameTests or Survival as passed.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHA_ORIGINAL = "0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
SHA_BASE_ZIP = "058bbf3a58176e57ebd7dd2e7352d5afd5f2f3826d15f51e83aca16bc0be9c05"
HISTORICAL_PREFIX = "assets/arsmagica2/sounds/"
BUNDLED_PREFIX = "assets/arsmagicalegacy/sounds/cp14/original/"
WORKFLOW = ROOT / ".github/workflows/arsmagica-legacy-integration.yml"
ZIP_BASE = ROOT / "ArsMagica_Restored_Forge_1.20.1_Source_v0.36.zip"
EVIDENCE = ROOT / "cp15_release_preflight_evidence.json"


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(data)
    return sha.hexdigest()


def source_audit(result: dict, checks: dict) -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    referenced = sorted(set(re.findall(r"arsmagica-fixes/([a-zA-Z0-9_./-]+\.py)", workflow)))
    applies = re.findall(
        r"^\s*python3\s+arsmagica-fixes/(v[a-zA-Z0-9_]+\.py)\s+arsmagica-upstream\s*$",
        workflow, flags=re.MULTILINE)
    missing = [name for name in referenced if not (ROOT / "arsmagica-fixes" / name).is_file()]
    syntax_errors = {}
    for name in referenced:
        path = ROOT / "arsmagica-fixes" / name
        if not path.is_file():
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=name)
        except (SyntaxError, UnicodeError, ValueError) as exc:
            syntax_errors[name] = str(exc)
    old_084 = (ROOT / "arsmagica-fixes/v084_cp3_final_original_arrays.py").read_text(encoding="utf-8")
    checks.update({
        "v036_baseline_archive_matches_sha": ZIP_BASE.is_file()
            and digest(ZIP_BASE) == SHA_BASE_ZIP,
        "workflow_references_400_plus_existing_python_files": len(referenced) >= 400 and not missing,
        "every_workflow_python_file_parses": not syntax_errors,
        "no_duplicate_applied_patch": len(applies) == len(set(applies)) and len(applies) >= 330,
        "last_cp13_patch_staged_once": applies.count("v302_cp13_paket4_worldgen_source_gate.py") == 1,
        "latest_patches_ordered": all(
            (a in applies and b in applies and applies.index(a) < applies.index(b))
            for a, b in (
                ("v286_cp14_final_audio_source_gate.py", "v287_cp1_inscription_slot_and_editor_safety.py"),
                ("v294_cp3_cp9_paket2_source_gate.py", "v295_cp10_mage_progressive_tiers.py"),
                ("v299_cp10_cp12_paket3_source_gate.py", "v300_cp13_rare_witchwood_aum_dressing.py"),
                ("v300_cp13_rare_witchwood_aum_dressing.py", "v301_cp13_witchwood_aum_gametests.py"),
                ("v301_cp13_witchwood_aum_gametests.py", "v302_cp13_paket4_worldgen_source_gate.py"))),
        "historic_v084_double_tail_removed": old_084.count("PASS v0.84: last 8") == 1
            and "\n,registryText)\n" not in old_084,
        "exactly_one_full_game_test_stage": workflow.count(
            "      - name: Forge GameTestServer – real CP12/CP13 runtime tests") == 1,
        "gradle_build_before_real_gametest": 0 < workflow.find(
            "      - name: ForgeGradle build and reobfuscation")
            < workflow.find("      - name: Forge GameTestServer – real CP12/CP13 runtime tests"),
        "actual_jar_verification_step": "      - name: Verify authentic mod JAR" in workflow,
    })
    result["workflowReferencedScripts"] = len(referenced)
    result["appliedUniquePatches"] = len(set(applies))
    result["missingSourceFiles"] = missing
    result["syntaxErrors"] = syntax_errors


def original_samples(result: dict, checks: dict, require: bool) -> dict[str, bytes] | None:
    given = os.environ.get("AM2_ORIGINAL_JAR", "").strip()
    if not given:
        if require:
            checks["required_original_jar_valid"] = False
            result["originalJarStatus"] = "REQUIRED_BUT_NOT_CONFIGURED"
        else:
            result["originalJarStatus"] = "not_supplied"
        return None
    path = Path(given).expanduser()
    if not path.is_file() or digest(path) != SHA_ORIGINAL:
        checks["required_original_jar_valid"] = False
        result["originalJarStatus"] = "INVALID_SHA_OR_MISSING"
        return None
    with zipfile.ZipFile(path) as archive:
        sample_names = sorted(n for n in archive.namelist()
            if n.startswith(HISTORICAL_PREFIX) and n.endswith(".ogg"))
        sound_events = json.loads(archive.read("assets/arsmagica2/sounds.json"))
        samples = {name[len(HISTORICAL_PREFIX):]: archive.read(name)
                   for name in sample_names}
    checks["required_original_jar_valid"] = (
        len(sample_names) == 110 and len(set(sample_names)) == 110
        and len(sound_events) == 89
        and all(data.startswith(b"OggS") for data in samples.values()))
    result["originalJarStatus"] = "verified_110_original_oggs" if checks[
        "required_original_jar_valid"] else "BAD_ORIGINAL_SAMPLE_INVENTORY"
    return samples


def jar_audit(result: dict, checks: dict, candidate: Path, originals: dict[str, bytes] | None,
              require: bool) -> None:
    checks["jar_is_existing_zip"] = candidate.is_file() and zipfile.is_zipfile(candidate)
    if not checks["jar_is_existing_zip"]:
        return
    with zipfile.ZipFile(candidate) as jar:
        names = set(jar.namelist())
        prefix = "com/github/minecraftschurlimods/arsmagicalegacy/"
        required_classes = (
            "ArsMagicaLegacy.class",
            "common/entity/EclipseRareWitchwoodAumFeature.class",  # CP13 v3.00
        )
        # Source package location is common/level, not common/entity.
        required_classes = (
            "ArsMagicaLegacy.class",
            "common/level/EclipseRareWitchwoodAumFeature.class",
            "common/entity/EclipseMageCombat.class",
            "common/entity/EclipseMagicBroom.class",
            "test/EclipseCP13GiantAumGameTests.class",
            "test/EclipseCP1CP2FinalSafetyGameTests.class",
            "common/entity/EclipsePaket3EntityGameTests.class",
        )
        checks["compiled_main_classes_and_discoverable_tests"] = all(
            prefix + name in names for name in required_classes)
        checks["forge_manifest_and_sound_registry"] = (
            "META-INF/mods.toml" in names
            and "assets/arsmagicalegacy/sounds.json" in names)
        if originals is not None:
            bundled = {n[len(BUNDLED_PREFIX):]: n for n in names
                       if n.startswith(BUNDLED_PREFIX) and n.endswith(".ogg")}
            checks["all_original_110_oggs_byte_exact_in_jar"] = (
                len(bundled) == 110 and bundled.keys() == originals.keys()
                and all(jar.read(bundled[name]) == content
                        for name, content in originals.items()))
        elif require:
            checks["all_original_110_oggs_byte_exact_in_jar"] = False
        result["jarSha256"] = digest(candidate)
        result["jarPath"] = str(candidate)
        result["jarOriginalOggCount"] = sum(
            n.startswith(BUNDLED_PREFIX) and n.endswith(".ogg") for n in names)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, help="Actual build output jar to inspect")
    p.add_argument("--require-original-assets", action="store_true",
                   help="Fail unless SHA-verified input 1.10.2 JAR supplies 110 OGGs")
    args = p.parse_args()
    result = {"checkpoint": "CP15 actual offline source/JAR preflight",
              "forgeBuildExecutedByThisTool": False,
              "gameTestsExecutedByThisTool": 0,
              "survivalOrMultiplayerVerified": False,
              "releaseApproved": False}
    checks = {}
    try:
        source_audit(result, checks)
        originals = original_samples(result, checks, args.require_original_assets)
        if args.jar is not None:
            jar_audit(result, checks, args.jar, originals, args.require_original_assets)
    except Exception as exc:
        result["exception"] = repr(exc)
        checks["preflight_completed_without_exception"] = False
    result["checks"] = checks
    bad = [key for key, passed in checks.items() if not passed]
    result["failedChecks"] = bad
    result["sourceAndOptionalJarPreflightPassed"] = not bad
    EVIDENCE.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print("CP15 OFFLINE PREFLIGHT", "PASS" if not bad else "FAIL")
    print("Scripts:", result.get("workflowReferencedScripts"),
          "Applied patches:", result.get("appliedUniquePatches"))
    if bad:
        print("Failed:", ", ".join(bad), file=sys.stderr)
        if result.get("syntaxErrors"):
            print("Python syntax errors:", json.dumps(result["syntaxErrors"], indent=2),
                  file=sys.stderr)
        return 1
    print("No Forge build / GameTest / Survival pass is implied by preflight.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
