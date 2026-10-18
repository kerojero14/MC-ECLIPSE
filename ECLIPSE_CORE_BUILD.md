# ECLIPSE Core 0.15.1 – Forge build

**Minecraft:** 1.20.1  
**Forge:** 47.4.10  
**Java:** 17  
**Gradle:** 8.8 (installed by GitHub Actions)  
**Required mod ID:** `eclipse_core` (never `eclipse`).

## CI workflow

The file `.github/workflows/build-eclipse-core.yml` compiles the full Java sources into an actual Forge mod JAR, validates `META-INF/mods.toml`, checks `EclipseCore.class`, and publishes the verified JAR as a GitHub Actions artifact.

The **complete ECLIPSE Core v0.15.1 source files are not in this repository yet**. Running this workflow without them cannot produce a valid mod. Never rename a source ZIP to `.jar`.

## One-file upload method

1. Download `ECLIPSE_Core_v0.15.1_Forge_1.20.1_SOURCE_ModID_Fix.zip` from this ChatGPT conversation.
2. On GitHub open **MC-ECLIPSE → Add file → Upload files** on `main`, and upload that **unchanged ZIP** into the repository root.
3. Commit. The workflow runs automatically on that ZIP change, unpacks the existing `ECLIPSE_Core_v0.15.1_Source/` folder, runs standalone Java tests and resources checks, and invokes the real `gradle build` task.
4. Once the GitHub Actions run succeeds, download `ECLIPSE_Core_Forge_1.20.1_v0.15.1` from the run's Artifacts section; the artifact includes the actual JAR and `SHA256SUMS.txt`.

If the build fails, examine the GitHub Actions **ForgeGradle compile and reobfuscate** step for actual Java/Forge API diagnostics. Standalone tests do **not** certify a Forge mod.

The existing `eclipse_dungeons` project is a separate mod and should not be overwritten or mixed into the Core archive.
