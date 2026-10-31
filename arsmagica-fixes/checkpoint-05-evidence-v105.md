# Ars Magica Restoration · CP5 v1.05 – Sechs originale Maschinen als Source-Ports

**Projektstand:** 27. Oktober 2026 · Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy` · GitHub-PR #48

**Originalvorlage:** benutzerseitige `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Die Daten wurden mit `javap -c -p` anhand der Originalklassen und der originalen PNG-Ressourcen überprüft. Die ursprünglichen Fertigungsrezepte wurden nach `am2.defs.AMRecipes` und die Maschinenslots/-logik nach `TileEntityArcaneDeconstructor`, `TileEntityMagiciansWorkbench` sowie den bisherigen CP5-Portklassen umgesetzt.

## Neu in diesem Doppel-Batch (v1.03 bis v1.05)

### 5. Arcane Deconstructor – v1.03

- Wirklich registrierter `arsmagicalegacy:arcane_deconstructor` als `BaseEntityBlock`, `BlockEntity`, BlockItem, ContainerMenu und GUI/Screen. Creative-Inventar, originales Survival-Crafting, World-Drop und deutsche/englische Namen enthalten.
- **Originales 16-Slot-Inventar:** Position 0 Input, Positionen 1–9 Output, Positionen 10–12 Charge-/Mana-Foci, Positionen 13–15 Keystone-Runen.
- **DARK Etherium allein** berechtigt zur Energieversorgung; Original-Basiszeit **200 Ticks** und **1,25 Etherium je Tick** = 250 Etherium je vollständigem Demontagevorgang. Milli-Etherium-Reste und Fortschritt sind dauerhaft im BlockEntity-NBT gespeichert. Provider werden nur über tatsächlich geladene Crystal-Wrench-/Conduit-Verbindungen abgefragt.
- Tatsächliche Rezeptumkehr ausschließlich bei real im Server-`RecipeManager` registrierten **Vanilla-/Forge-Crafting-Rezepten mit genau einem Output**: Die Ausgabe wird aus den Ingredients erzeugt. Die vollständige Rückgabe muss *vor* jeder Stromabbuchung in die neun Output-Slots passen. Zutatenreste/verschiedene Tag-Alternativen werden defensiv behandelt. Rezepte mit Container-Items, beschädigte Gegenstände und Items mit potenziell exploitbarem NBT werden nicht rückverwandelt.
- Permanente Anti-Duplizierungslogik: nur ein Input wird nach einem bezahlten vollständigen Ablauf verbraucht, keine Ausgabe bei Platzmangel oder fehlendem DARK; Vergleich und Output-Prüfung werden beim tatsächlichen Commit erneut durchgeführt. Per-Maschine-Rezeptcache verhindert einen vollständigen Rezept-Scan pro Server-Tick.
- **Originalrezept `IGR / WDW / WWW`:** I `standard_focus`, G farbloses Glas, **R `pure_essence_core` (ursprünglich ItemCore Meta 2)**, W **`witchwood_planks`**, D **`deficit_crystal`**. Dieser Originalabgleich wurde durch eigene verbindliche Quellcodeassertions abgesichert.
- Originale 16×16-Blockseiten **Top**, **Front**, **Side**, **Bottom**, die aus der Benutzer-JAR bytegenau übernommen wurden, sowie sichtbare normale/aktive Front für das Forge-Blockmodell.
- **5 Forge-GameTests (noch nicht ausgeführt):** Zerlegen einer echten Eisen-Spitzhacke zu drei Eisenbarren/zwei Stöcken gegen exakt 250 DARK, kein Gratis-Zerlegen, Output-Schutz, NBT-Roundtrip nach einem bezahlten Tick, original 16 Slots und echtes Vanilla-Rezept.

**Wesentlich noch offen:** historische Zerlegung von `SpellComponent`-/`ItemSpell`-NBT einschließlich Spezialzaubern, historische Foci-Modifikatoren der Demontage, animierte Original-TESR/Partikeleffekte, Kyoto-/Keystone-Zugriffsregeln. Keine vollständige Geräte-Parität behauptet.

### 6. Magician's Workbench – v1.04

- Wirklich registrierter `arsmagicalegacy:magicians_workbench` als Forge Block/BlockEntity, BlockItem, Menü und GUI. Zwei echte Server-`RecipeManager`-Crafting-Aktionen werden über die beiden GUI-Buttons `Craft A`/`Craft B` ausgelöst. Die Clientseite kann keine willkürlichen Ergebnis-Items vorgeben; serverseitiger Rezeptfund und tatsächliche ItemStacks entscheiden.
- **48 historische Inventarplätze:** 0–8 erste 3×3-Crafting-Matrix, 9–17 zweite zunächst 2×2-Matrix (nach Upgrade 3×3), 18–44 **27 Lagerplätze**, 45–47 drei Keystone-Runen.
- Crafting mit echter `CraftingContainer`, `CraftingRecipe`, `recipe.assemble()` und `recipe.getRemainingItems()`. Der Server simuliert sämtliche nachfolgenden 48 Inventarslots *auf einer Kopie* und übernimmt alles nur, wenn auch das Rezept-Ergebnis und alle Crafting-Remainder vollständig in die historischen 27 Lagerplätze passen. Dadurch kann ein volles Lager keine Gratis-Items oder verlorene Zutaten erzeugen.
- Echte Forge ItemHandler-Automatisierung sieht nur **27 Storage-Slots**, niemals die beiden Crafting-Felder oder geheimen Runenslots. Zwei Upgrade-Bits `UPG_CRAFT=1` und `UPG_ADJ_INV=2`, NBT-persistiert, plus die Workbench-Rezeptgedächtnis-Liste (Ergebnis, verwendete Inputs, Grid und Locked-Flag, bis zu 16 Einträge).
- **Originalrezept `COC / SWS / LHL`:** C Crafting Table, **O weißer Teppich (historisch Carpet Meta0)**, S Holzstufen, W Stämme, L Holzplanken, H Truhe. Die ausdrücklich originale Crafting-Upgrade-Rezeptfolge ist als shapeless **Workbench + Chest + 2 Crafting Tables + Gold Ingot** umgesetzt. Das zweite Storage-Upgrade ist ausdrücklich ein **1.20.1-Portzusatz**, keine angebliche zweite Original-Item-ID.
- Vollständiger **64×128-Original-Workbench-TESR-Atlas**, daraus pixelgenauer und byteverifizierter 16×16-Preview-Ausschnitt sowie die echte **34×34-Original-Workbench-Upgrade-Textur** sind eingebunden; kompletter Original-3D-Schubladenrender bleibt für spätere Politur archiviert.
- **5 Forge-GameTests (noch nicht ausgeführt):** echte Stöcke in Matrix A, echte zweite 2×2-Matrix, Crafting-Upgrade mit Save/Reload, Lager-voll-Schutz, gespeicherte Rezepte plus nur 27 exponierte Storage-Slots.

**Wesentlich noch offen:** Das über `UPG_ADJ_INV` speicherbare Nachbarinventar-Flag sorgt derzeit nicht für echtes Rezept-Pulling aus angrenzenden Inventaren; originaler animierter Workbench-3D-/Schubladenrenderer und Runen-/Keystone-Berechtigung bleiben ebenfalls ausstehend.

## Gesamt-CP5: Quellcodeport und Testbasis

| Originalgerät | Quelle/Phase | Status |
|---|---|---|
| Essence Refiner | v0.98 | Quellcode-Port, 25 historische Rezeptkombinationen; 7 Forge-Testmethoden |
| Calefactor | v0.99 | Quellcode-Port; neun Slots, echte Smelting Recipes, Mana/Charge-Focus und Originalgrafiken; 5 Methoden |
| Arcane Reconstructor | v1.00 | Quellcode-Port; 19 Slots, Haltbarkeitsreparatur und Focus-Kosten; 5 Methoden |
| Armor Imbuer | v1.01 | Quellcode-Port; vier Slots, XP-Berechtigung, 14 originale Tier-IV-Imbuement-IDs; 5 Methoden |
| **Arcane Deconstructor** | **v1.03** | **Neuer Port**: 16 Slots, DARK-250-Etherium-Transaktion, Rezept-Umkehr, GUI/Textures; **5 Methoden** |
| **Magician's Workbench** | **v1.04** | **Neuer Port**: 48 Slots, zwei Crafting-Matrizen, 27er-Lager, zwei Upgrade-Flags; **5 Methoden** |
| **Insgesamt** | **1.5.0-restored.105** | **6/6 Geräte im Quellcode registriert, 32 Forge-GameTests als Quellcode vorbereitet** |

### Grafiken aus der Original-JAR (PNG SHA-256)

| Originalsprite | SHA256 |
|---|---|
| Deconstructor top | `f0c52375fdd417866488957142e9dcff9398f77913576c43a7da9585be4c7c93` |
| Deconstructor front | `a509e70bb4d3e1e64ca0d15a019d9aea3ccc8623918f26c06610458b2bdf5840` |
| Deconstructor side | `ee5fcbe2d7b0f2dc57373a7741b623e62c5a2079ed1d63fc876d39e0a22e69f0` |
| Deconstructor bottom | `193389b6466b8028e51e9e94f3e75f3984aa66c8c850fd01da1c9a57bfbf2fa4` |
| Workbench 64×128 original atlas | `fcbecdfc129ae952ad11b6b7976d3e891ff00fd3f3b6c623fe3b98d15a961903` |
| Workbench 16×16 block preview | `e7724d2d365b6f6b72f14aa5eddd774170fd5dcb9f08aee4afdf7031d8a53561` |
| Workbench Upgrade original sprite | `7cd2bba6557e966a4056641e58e1841548df7d8c4e70abecb6301b6607702fa8` |

Die Archiv-Base64-Texte wurden jeweils über Git-Blob-Prüfsummen mit der Benutzer-Original-JAR abgeglichen. Der v1.05b-Installer prüft erneut die SHA256s, bevor er die tatsächlichen Forge-Ressourcen installiert.

### Source-Gates und Build-Fortsetzung

GitHub-Dateien:
- `arsmagica-fixes/v103_cp5_arcane_deconstructor.py`
- `arsmagica-fixes/v104_cp5_magicians_workbench.py`
- `arsmagica-fixes/v105_cp5_last_two_gametests.py`
- `arsmagica-fixes/v105b_cp5_original_last_machine_textures.py`
- `arsmagica-fixes/v105c_cp5_last_two_creative.py`
- `arsmagica-fixes/test_v105_cp5_last_two_machines.py`

Beide bestehenden Workflows wenden die neuen CP5-Skripte **nach** den v1.02-Schritten der vorigen vier Maschinen und **vor** dem abschließenden Source-Fidelity-Gate an. Die Workflows sind weiterhin ausschließlich manuell (`workflow_dispatch`) ausführbar, weil das GitHub-Actions-Limit für das Projekt ausgeschöpft ist. `arsmagica-fixes/build_without_actions.py --prepare-only` kann in einer späteren Codespaces-Umgebung nur die Python-Overlays installieren, ohne eine JAR zu erzeugen. Die finale Gradle-/Java-17-Kompilierung und alle GameTests sind ausdrücklich noch ausstehend.

**CP5-Status: ALLE SECHS QUELLCODE-PORTS VORHANDEN; historische Mechanik-/Visual-Parität und Runtime-Abnahme OFFEN.** Noch **nicht** „CP5 DONE“ als vollständig spielgetestetes Original. Finale JAR erst gemeinsam nach Abschluss aller Checkpoints.
