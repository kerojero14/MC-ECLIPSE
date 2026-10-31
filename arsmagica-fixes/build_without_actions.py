#!/usr/bin/env python3
"""Build Ars Magica Forge 1.20.1 without GitHub Actions minutes.

Usage in Codespaces/Linux with Git, Bash, Python>=3.11, JDK17, internet:
    python3 arsmagica-fixes/build_without_actions.py --gametest

Runs the real shell steps from the integration workflow, preserving all
historical overlay order. No Actions runner or cloud artifact storage needed.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "arsmagica-upstream"
LOGS = ROOT / "local-build-logs"
WORKFLOW = ROOT / ".github/workflows/arsmagica-legacy-integration.yml"
STOP = "Upload diagnostics (also when failed)"

def steps():
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines(keepends=True)
    result = []
    i = 0
    while i < len(lines):
        if not lines[i].startswith("      - name:"):
            i += 1
            continue
        name = lines[i].split("name:", 1)[1].strip().strip("'\"")
        if name == STOP:
            break
        i += 1
        start = i
        while i < len(lines) and not re.match(r"^ {6}- (?:name:|uses:)", lines[i]):
            i += 1
        block = lines[start:i]
        for k, line in enumerate(block):
            match = re.match(r"^ {8}run:\s*(?:\|[-+]?\s*|(.+))$", line.rstrip("\n"))
            if not match:
                continue
            if match.group(1):
                script = match.group(1).rstrip() + "\n"
            else:
                script_lines = []
                for source in block[k + 1:]:
                    if source.strip() and not source.startswith(" " * 10):
                        break
                    script_lines.append(source[10:] if source.startswith(" " * 10) else source)
                script = "".join(script_lines)
            result.append((name, script))
            break
    return result

def run(command, log, env):
    LOGS.mkdir(exist_ok=True)
    print("\n==>", " ".join(command), "\n   LOG:", log, flush=True)
    with log.open("w", encoding="utf-8") as output:
        proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True,
                                errors="replace", bufsize=1)
        try:
            for line in proc.stdout:
                output.write(line)
                output.flush()
                print(line, end="", flush=True)
        except KeyboardInterrupt:
            proc.terminate()
            raise
        return proc.wait()

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--gametest", action="store_true",
                   help="Run the actual Forge GameTestServer after producing a JAR")
    p.add_argument("--prepare-only", action="store_true",
                   help="Apply overlays but stop before Gradle compilation")
    p.add_argument("--reset-upstream", action="store_true",
                   help="Explicitly remove generated upstream tree and restart clean")
    p.add_argument("--check-only", action="store_true",
                   help="Offline source audit + show stages and environment; no build")
    p.add_argument("--require-original-assets", action="store_true",
                   help="Require SHA-verified AM2_ORIGINAL_JAR and all 110 OGGs in the candidate JAR")
    args = p.parse_args()
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or newer is required.")
    # CP15 static preflight does NOT need Forge, Maven or Java 17; it
    # validates every referenced patch's syntax and correct ordering.
    audit_cmd = [sys.executable, str(ROOT / "arsmagica-fixes/cp15_release_preflight.py")]
    if args.require_original_assets:
        audit_cmd.append("--require-original-assets")
    audit = subprocess.run(audit_cmd, cwd=ROOT)
    if audit.returncode:
        sys.exit("CP15 source/original-asset preflight failed; read cp15_release_preflight_evidence.json")
    for tool in ("bash", "git", "java", "unzip", "sha256sum"):
        if not shutil.which(tool) and not args.check_only:
            sys.exit("Required tool missing: " + tool)
    version = "Java not installed"
    if shutil.which("java"):
        proc = subprocess.run(["java", "-version"], text=True, capture_output=True)
        version = (proc.stderr or proc.stdout).splitlines()[0]
    java17 = re.search(r'\bversion "17(?:\.|")', version) is not None
    if not java17 and not args.check_only:
        sys.exit("Java 17 required; selected version is: " + version)
    source = ROOT / "ArsMagica_Restored_Forge_1.20.1_Source_v0.36.zip"
    if not source.exists() or not WORKFLOW.exists():
        sys.exit("Repository root ZIP or integration workflow missing.")
    ordered = steps()
    if len(ordered) < 60:
        sys.exit(f"Expected >=60 actual CI shell steps; found {len(ordered)}")
    essentials = ("Select and extract v0.36 restoration source",
                  "Apply restoration v0.36 to upstream",
                  "ForgeGradle build and reobfuscation",
                  "Verify authentic mod JAR")
    # The workflow has its own GameTestServer stage; the local runner
    # schedules that task once, AFTER the candidate JAR is verified.
    # Otherwise --gametest ran the suite twice, and plain builds ran it
    # unexpectedly. Keep the stage name explicit so a renamed workflow
    # fails closed instead of silently reintroducing tests.
    workflow_gametest = "Forge GameTestServer – real CP12/CP13 runtime tests"
    if [name for name, _ in ordered].count(workflow_gametest) != 1:
        sys.exit("Expected exactly one Forge GameTestServer workflow stage.")
    for expected in essentials:
        if not any(name == expected for name, _ in ordered):
            sys.exit("Missing critical upstream workflow step: " + expected)
    print(f"Java: {version}; CI shell stages: {len(ordered)}", flush=True)
    if args.check_only:
        print("JDK17 available:", bool(java17))
        print("Forge network access and actual Java compilation NOT checked.", flush=True)
        for n, (name, _) in enumerate(ordered, 1):
            print(f"{n:02d} {name}")
        return
    if args.reset_upstream and UPSTREAM.exists():
        print("Removing ONLY generated checkout", UPSTREAM, flush=True)
        shutil.rmtree(UPSTREAM)
    if UPSTREAM.exists():
        sys.exit("Build checkout already exists. To start fresh, use --reset-upstream.")
    # Never allow an older dist/ jar to masquerade as the latest build
    # when a new compilation silently fails or outputs a different name.
    dist = ROOT / "dist"
    if dist.exists():
        print("Removing stale generated dist/ before new build", flush=True)
        shutil.rmtree(dist)
    # Match GitHub Actions' ForgeGradle dependency profile. Without
    # GITHUB_ACTIONS=true the upstream build.gradle.kts enables extra
    # optional dev runtime mods (e.g. PotionBundles) that CI excludes,
    # creating a different dependency graph and spurious resolution errors.
    env = dict(os.environ, CI="true", GITHUB_ACTIONS="true",
               GITHUB_WORKSPACE=str(ROOT))
    clone = ["git", "clone", "--depth", "1", "--branch", "version/1.20.1",
             "https://github.com/MinecraftschurliMods/Ars-Magica-Legacy.git", str(UPSTREAM)]
    if run(clone, LOGS / "00-clone-upstream.log", env):
        sys.exit("Upstream checkout failed. See local-build-logs/00-clone-upstream.log")
    for index, (name, script) in enumerate(ordered, 1):
        if name == workflow_gametest:
            print("GameTestServer reserved for the final post-build stage; "
                  "skipping inline workflow invocation.", flush=True)
            continue
        if args.prepare_only and name == "ForgeGradle build and reobfuscation":
            print("All restoration overlay steps applied; stopped before Gradle.")
            return
        print(f"\n[{index}/{len(ordered)}] {name}", flush=True)
        logname = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60]
        status = run(["bash", "-eo", "pipefail", "-c", script],
                     LOGS / f"{index:02d}-{logname}.log", env)
        if status:
            sys.exit(f"FAILED step {index} ({name}), exit={status}. "
                     "The generated JAR is NOT release-verified. See local-build-logs/.")
    jars = list((ROOT / "dist").glob("*.jar"))
    if len(jars) != 1:
        sys.exit("Build did not produce exactly one candidate mod JAR in dist/.")
    # Verify real compiled classes, Forge manifest and 110 byte-exact
    # original OGGs when requested. Never trust filename alone.
    check = [sys.executable, str(ROOT / "arsmagica-fixes/cp15_release_preflight.py"),
             "--jar", str(jars[0])]
    if args.require_original_assets:
        check.append("--require-original-assets")
    if subprocess.run(check, cwd=ROOT, env=env).returncode:
        sys.exit("CP15 actual JAR audit failed; NOT a verified release. "
                 "See cp15_release_preflight_evidence.json")
    print("\nCOMPILED AND STATIC-JAR-VERIFIED CANDIDATE:", jars[0], flush=True)
    if args.gametest:
        eula = UPSTREAM / "run/gameTestServer/eula.txt"
        eula.parent.mkdir(parents=True, exist_ok=True)
        eula.write_text("eula=true\n", encoding="utf-8")
        test_cmd = ["bash", "-eo", "pipefail", "-c",
                    "cd arsmagica-upstream && ./gradlew --no-daemon runGameTestServer"]
        status = run(test_cmd, LOGS / "forge-gametest-server.log", env)
        if status:
            sys.exit("GameTestServer FAILED. Compiled JAR exists, but it is NOT a "
                     "release-ready artifact; see local-build-logs/forge-gametest-server.log")
        print("GameTestServer process exited 0. Check the actual game test "
              "counts/output in forge-gametest-server.log; this is NOT "
              "a client/Survival/multiplayer pass.", flush=True)
    else:
        print("GameTestServer NOT run. Repeat with --reset-upstream --gametest "
              "to validate gameplay.", flush=True)
    print("Output candidate (not automatically release-approved):", jars[0], flush=True)
    print("CP15 audit:", ROOT / "cp15_release_preflight_evidence.json", flush=True)
    print("Logs:", LOGS, flush=True)

if __name__ == "__main__":
    main()
