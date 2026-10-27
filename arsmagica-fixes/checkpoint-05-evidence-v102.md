# Ars Magica CP5 – Doppel-Batch v1.02: Arcane Reconstructor + Armor Imbuer

**27. Oktober 2026** · **Minecraft:** 1.20.1 · **Forge:** 47.4.10 · **Java:** 17 · **Mod-ID:** `arsmagicalegacy` · PR #48.

**Originalquelle:** vom User gelieferte `ArsMagica2-1.10.2-1.5.1-19.jar` (SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`), untersucht mit `javap -c -p` insbesondere `am2.blocks.tileentity.TileEntityArmorImbuer`, `TileEntityArcaneReconstructor`, `am2.armor.ArmorHelper`, `am2.container.ContainerArmorInfuser` und `am2.defs.AMRecipes`. Original-Block-MCP-Zuordnung zusätzlich geprüft: `field_150404_cg` = Teppich, `field_150381_bn` = Enchanting Table, `field_150343_Z` = Obsidian.

## 3/6 – Arcane Reconstructor (v1.00)

**Neu als tatsächlicher Java-Code** über `arsmagica-fixes/v100_cp5_arcane_reconstructor.py`:

- Registrierter `arsmagicalegacy:arcane_reconstructor` mit echtem Block, `BlockEntity`, `BlockEntityType`, `BlockItem`, 19-Slot-Menü und einem Forge-Client-Screen.
- Originalinventar: **0–2** Charge-/Mana-Focus, **3** aktives Werkzeug, **4–9** Reparaturwarteschlange, **10–15** fertig reparierte Ergebnisse, **16–18** Rune/Keystone. Die Queues nehmen tatsächlich beschädigte ItemStacks an; fertige Items werden nie direkt aus dem Nichts erzeugt.
- **Ein Haltbarkeitspunkt nach 20 Ticks**; jedes echte Charge Focus verkürzt den Takt um 5 Ticks, mindestens 5.
- **250 Etherium pro Haltbarkeitspunkt**; Mana Focus reduziert die Kosten schrittweise auf **150 → 100 → 75**. Der echte EtheriumProvider muss den ganzen Betrag vor dem Haltbarkeitsgewinn abbuchen können.
- Serverseitige Warteschlangen-/Ausgabeprüfung, pausierender Fortschritt bei fehlender Energie, echte NBT-Speicherung des Inventars/Reparaturzählers/Crystal-Wrench-Powerlinks, Schutz gegen Einfügung in Reparatur-/Ausgabefächer.
- Tatsächliches historisches Minecraft-Crafting `SWS / VDV / SOS`: Stone, Magic Wall, Vinteum Dust, Diamond, Obsidian.
- **5 Java-Forge-GameTests**: Reparatur-/Energiekosten, kein Gratis-Reparieren, beide Fokus-Upgrades, korrekter Transfer in den ersten Ausgabeplatz, NBT-/Progress-/Links-Roundtrip.

**Originalität der grafischen Quelle:** Das vollständige 32×32-`assets/arsmagica2/textures/blocks/custom/Arcane_Reconstructor.png` aus der Benutzer-JAR wurde als `arsmagica-fixes/assets/original_arcane_reconstructor_atlas.b64` byteidentisch gespeichert und wird durch `v102b` mit PNG-SHA256 **`0a9e183540b001f1f5d32ad0427f1d0541d220a30920b31887258c2c1f30244e`** eingebunden.

**Weiter offene Grafik-Originaltreue:** Die alten Reconstructor-`ring1.obj`, `ring2.obj`, `ring3.obj` und `main.obj` sowie deren Rotationsanimation sind **noch nicht** portiert. Der aktuelle Forge-Block ist zunächst sichtbar mit einem einfachen Modell und der historischen Textur. Kein Anspruch auf einen voll animierten historischen OBJ-Renderer.

## 4/6 – Armor Imbuer (v1.01)

**Neu als tatsächlicher Java-Code** über `arsmagica-fixes/v101_cp5_armor_imbuer.py`:

- Registrierter `arsmagicalegacy:armor_imbuer`, vier Original-Inventarpositionen, echter Block/BE/Item, Container-Menu, Client-Screen und Buttons für historische Infusions-IDs.
- Der Original-Armor Imbuer ist **kein gewöhnlicher Etherium-Kochapparat**: `TileEntityArmorImbuer.imbueCurrentArmor(ResourceLocation)` delegiert an `ArmorHelper.imbueArmor`, das **Rüstungs-XP** prüft. Port berechnet die ursprüngliche Mindeststufe **30 + 12 × TierOrdinal**; die implementierten Tier-IV-IDs benötigen Level 66. Das XP wird aus dem tatsächlich gespeicherten `AMArmorProperties.infusedXP` abgezogen, `XPLevel` neu berechnet.
- Server prüft reale ItemArmor-Klasse, richtige Slotart (Helmet/Chest/Leggings/Boots), vorhandene XP und doppelte Infusionen vor der Veränderung. Vanilla-Button-Pakete sind nicht autoritativ: Server führt `clickMenuButton` aus.
- **14 historische Tier-IV-Imbuement-IDs** aus dem Original-JAR: `wtrbrth`, `freedom`, `fireprot`, `fallprot`, `recoil`, `highjump`, `lightstep`, `lifesave`, `healing`, `hungerup`, `wtrwalk`, `minespd`, `swimspd`, `dispel`. NBT wird wie früher in `AMArmorProperties.armorEffects` als durch `|` getrennte IDs gespeichert.
- Erste **tatsächlich ausgeführte Forge-Effekte als Quellcode**, nicht nur registrierte Namen: Water Breathing, Fire Resistance, Jump Boost, Regeneration, Mining Speed, Recoil, Hunger Support, Fall/Swim/Lightstep-Buffs. Die Wirkung wird nur von angelegter Rüstung ausgelesen. Die exakte alte Effekt-Detailsemantik für `freedom`, `lifesave`, `wtrwalk`, `dispel` und die früheren Damage-Reduction-Infusionsstufen ist ausdrücklich **noch offen** – vorhandene IDs sind nicht mit fertigen Spezialeffekten gleichzusetzen.
- Das originale **craftbare Rezept `ACA / OPO / OOO`** aus AMRecipes: A Crafting Altar, C Teppich beliebiger Farbe (`minecraft:wool_carpets`), O Obsidian, P Enchanting Table.
- **5 Java-Forge-GameTests**: alle 14 ID-Bezeichnungen, kein Tier-IV ohne Armor-XP, echte XP-Abbuchung und doppelte Anwendung verweigert, Boots-only-Freiheit auf Helm verboten, Rüstungs-NBT bleibt bei Server-Speicherung erhalten.

**Originalgrafik:** Die originalen `armor_infuser_top.png` (SHA256 `4b074fd264f0048ee70386154149767899264de983bc0a5230beaa0d7374c422`) und `armor_infuser_bottom.png` (SHA256 `f3c07c61c8500802a58891d9f104d89dd4ee2a98356bef5eace162e29b55d362`) sind byteidentisch aus der Benutzer-JAR übernommen und werden durch `v102b` installiert. **Die ursprüngliche animierte Side-PNG und die Multiblock-Abnahme fehlen noch**, daher verwendet die aktuell vereinfachte Welt-Blockansicht für die Seiten zunächst die verifizierte Oberseite; kein falscher Anspruch auf Originalseiten.

## CP5-Stand nach Doppel-Batch

| Originalmaschine | Stand Quellcode | Offene Freigabe |
|---|---|---|
| Essence Refiner | v0.98 SOURCE-PORT, 25 Originalrezepte, 7 Forge-Testmethoden | Forge-Build, GUI-Finish, Keystone |
| Calefactor | v0.99 SOURCE-PORT, 220-Ticks/0,85 Etherium, Foci, 5 Tests | Sonderboni, GUI, Server |
| **Arcane Reconstructor** | **v1.00 SOURCE-PORT**, echte Werkzeuge, Slots, Power und 5 Tests | OBJ-Ringe, Server/Multiplayer |
| **Armor Imbuer** | **v1.01 SOURCE-PORT**, Armor-XP, 14 historische IDs und 5 Tests | Spezielle Infusionseffekte, animierte Side, Multiblock |
| Arcane Deconstructor | **OFFEN** | Historische Demontage, Beute, Energie, GUI |
| Magician's Workbench | **OFFEN** | Extra-Crafting, Slotregeln, GUI |

**Damit vier von sechs Maschinen substantiell als Source-Ports vorhanden; CP5 insgesamt **NICHT** abgeschlossen.** Der Originalvergleich zeigt noch offene Mechanikdetails, die als Restarbeit erfasst bleiben.

## Exakter neue Testumfang und Pipeline

- v1.00/1.01: beide Maschinen als realer Java-Source-Overlay, Original-Crafting, Menüs, Creative-Items, BlockEntity-NBT, echte Aktionen und erste Gameplayeffekte.
- v1.02: `v102_cp5_two_machines_gametests.py` legt **10 weitere Forge-GameTests** an (5 + 5).
- `v102b_cp5_original_machine_art.py` decodiert und prüft die drei Original-PNG-SHA256s.
- `v102c_cp5_two_machines_creative.py` registriert die zwei Maschinen im Creative-Inventar und erhöht die Version auf `1.5.0-restored.102`.
- `test_v102_cp5_two_machines.py` prüft Source-Registrierung, GUI, Rezepte, Infusions-IDs/XP, echte Reparaturkosten/Slots, PNG-Hashes, Creative und zehn GameTest-Methoden.
- Bereits definiert waren **7 + 5 = 12** CP5-GameTests; neu **10**, also **22 CP5-Forge-GameTests im Quellcode**. Noch kein GameTestServer ausgeführt.
- Beide GitHub-Workflows rufen die neuen Scripts **nach v0.99** und vor der Java17-Analyse auf. Sie bleiben **manuell auslösbar**, automatische Push/PR-Ausführung pausiert, damit kein erschöpftes Actions-Kontingent angetastet wird.

**Keine JAR erstellt und keine Forge-Kompilierung durchgeführt, wie gewünscht.** Quellcode-Fertigmeldung bezieht sich ausschließlich auf die hier beschriebenen implementierten Maschinenbestandteile, nicht auf vollständige Originaltreue oder bestätigte Spielbarkeit.
