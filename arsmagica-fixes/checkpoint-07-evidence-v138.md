# Ars Magica Restoration – CP7 v1.38: Keystone Chest, Door, Trapdoor

**Stand:** 28.10.2026 · Minecraft 1.20.1 / Forge 47.4.10 / Java 17 · Mod-ID `arsmagicalegacy` · Codeversion `1.5.0-restored.138`

## Originalabgleich (Benutzer-JAR)

Referenz: `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Mit `javap -c -p` ausgewertet:

- `am2.blocks.tileentity.TileEntityKeystoneChest`: genau **30** Inventarpositionen, **0–26 Lager**, **27–29 Rune**.
- `am2.container.ContainerKeystoneChest`: Rune-Positionen **x62, x80, x98 / y8**, jeweils `SlotGhostRune`, 27 echte Lager-Slots x8..152/y30..66, Player y98..134, Hotbar y156.
- `am2.container.slot.SlotGhostItem`: Ghost-Runen werden beim Einsetzen **nicht** als echtes Item aus dem Cursor konsumiert; maximale Anzeigestackzahl 1, `mayPickup=false`. Sie sind *Metadaten/Schlossvorlage*, nicht die echten physischen Rune-Stacks.
- `am2.blocks.tileentity.TileEntityKeystoneDoor`: drei Ghost-Runen, Schlüssel nicht zwingend in Hand oder Hotbar.
- `am2.container.ContainerKeystoneLockable`: drei Ghost-Rune-Slots x62/80/98, y8, Spieler y40..76/98.
- `am2.utils.KeystoneUtilities.canPlayerAccess`: Schlüssel **0** = unverschlossen; ansonsten ein exakt zur Reihenfolge passender Keystone im **normalen Spielerinventar**, wahlweise unabhängig von aktiver Hand; USE/BREAK getrennte Rechteanfragen.
- `am2.blocks.BlockKeystoneDoor`, `am2.blocks.BlockKeystoneTrapdoor`: autorisierte Rechtsklick-Aktivierung, Sneak-UI zum Festlegen der Kombination, unbefugtes Abbauen ablehnen.

## Quellcode seit CP6 v1.32

### v1.33 – Servergesicherte Keystone Chest

`v133_cp7_secure_keystone_chest.py` erzeugt registrierte `EclipseKeystoneChestBlock` und `EclipseKeystoneChestBlockEntity` mit `ItemStackHandler(30)`, 27 nutzbaren Lagerplätzen und drei One-Item-Runenvorlagen. `EclipseKeystoneAccess` berechnet den originalen dreifach geordneten Farbcode. Rechteprüfung basiert ausschließlich auf dem gespeicherten BlockEntity-Inventar und der **tatsächlichen** Keystone-NBT im Spielerinventar. Keine freigegebene Forge-ItemHandler-Capability für Mods/Hopper, sodass Schlosskontrollen nicht durch `getCapability` umgangen werden. NBT-Import akzeptiert nur Slots 0–29 und geeignete reale Inhalte – feindliche `Size`-Werte verändern die Slotanzahl nicht.

### v1.34 – Originales Chest-Menü

`v134_cp7_chest_gui_and_permissions.py` ergänzt das echte registrierte MenuType, ClientScreen mit byteidentischer **256×256-Original-GUI** (SHA256 `986418362322cae20388553d338701069ff07aea60265b2494e674810cc3c89b`) und originale Slot-Koordinaten. Die drei Rune-Slots kopieren ausschließlich **ein Ghost-Abbild**, ohne die eingelegte echte Rune zu verbrauchen. Shift-Click der Ghost-Slots ist blockiert. `stillValid` kontrolliert kontinuierlich BlockEntity, geladene Chunks, Spielerabstand und aktuell passende Keystone-Rechte; entfernter Schlüssel invalidiert bestehende GUI. `EclipseKeystoneBreakProtection` lehnt unerlaubtes Abbauen ab. Beim echten Chest-Abbau werden nur die 27 echten Lagerstacks gedroppt; Ghost-Schlossrunes niemals dupliziert.

### v1.35 – Chest-GameTests

**6 Java-Forge-GameTests definiert**, u.a. Slotaufteilung, exakte Rune-Reihenfolge, ein Keystone außerhalb der Hotbar, GUI bei Schlüsselverlust, unbefugtes Abbauen und NBT-Roundtrip mit manipuliertem `Size`.

### v1.36 – Door und Trapdoor

`v136_cp7_door_trapdoor_and_lock.py` ergänzt zwei echte Blockarten (`DoorBlock`, `TrapDoorBlock`) statt nur Modelle oder Item-Platzhalter sowie einen registrierten gemeinsamen `EclipseKeystoneLockBlockEntity`. Die zweistöckige Tür besitzt die Schloss-BE nur im unteren Block; ein Klick oder Break am oberen Block prüft dieselbe untere BE. Unbefugte Benutzung/Abbau wird serverseitig abgewiesen, autorisiertes normales Rechtsklicken verwendet die Vanilla-Blockzustandsänderung. Sneak+Rechtsklick öffnet das Rune-Editor-Menü. Drei Ghost-Rune-Slots mit sicherer NBT-Persistenz, kein öffentliches ItemHandler-Automations-API.

### v1.37 – Lock-GUI und Originalgrafiken

`v137_cp7_lock_gui_original_models.py` ergänzt ein registriertes reales `EclipseKeystoneLockMenu` mit drei Ghost-Runen-Slots (x62/80/98, y8), 36 Spielerinventar-Slots, Öffnungsberechtigung und Server-Klick-Kontrolle. Original-GUI-Atlas SHA256 `55f9ae996443d8ad6d01b5da56ab12cc97e3411d8e27161287cb4749006d8005`.

Originale animierte Door/Trapdoor-PNGs aus Nutzer-JAR, bytegenau nach SHA256 geprüft:

- Lower Door `0355ddd81ba03a88936d68598559d047a8b19e34fea8ea2a5ccc21eadd65103a`.
- Upper Door `d52aff7e949c293745c2933a0bcaa07a1862325c7b5567de87d9d95ddda3ef29`.
- Trapdoor `53cc950858e5f3db509d536085ec73a59bdfe94c1694aaea9885d6539c171606`.

Alle drei besitzen `.mcmeta` mit Original-`frametime=2` sowie 1.20.1-Blockstates (64 Türvarianten/32 Falltürvarianten) und passende Vanilla-Geometrie-Elternmodelle. Die **zweigeteilte Door** dropt bei einem echten Abbau ihren Itemblock nur von der unteren Hälfte, nicht zweimal.

### v1.38 – Door/Trapdoor-GameTests und Source-Gate

Zusätzlich **6 Java-Forge-GameTests**, insgesamt **12 neue CP7-Forge-GameTests** als Quellcode. Tests für Ghost-Runen, Schlüssel im gesamten Inventar, fehlenden oder falsch geordneten Code, BreakEvent und NBT-Sicherheit. `test_v138_cp7_keystone_source_gate.py` prüft 25 Source-/Registrierungs-/Ressourcenpunkte einschließlich Original-PNG-SHA256, Blockstate-Anzahl, Ghost-Slot-Verhalten und Door-Item-Antidupe-Loot-Condition.

Beide GitHub-Workflows wurden in der Patch-Reihenfolge `v133 → v134 → v135 → v136 → v137 → v138 → source gate` aktualisiert. Sie bleiben **`workflow_dispatch`** und wurden nicht ausgeführt.

## Belegte Grenzen – CP7 bleibt PARTIAL

**0 neue CP7-GameTests ausgeführt.** Aktueller Java17-/Forge-47.4.10-Compile und Survival-/Server-/Multiplayer-Ergebnis sind weiterhin **nicht bestätigt**. Insbesondere:

- **Spell-Sealed Door**: historischer `TileEntitySpellSealedDoor` mit Komponentenfolgen, Zeitfenstern und UI nicht portiert.
- **Cross-Dimension Keystone-Portal**: aktueller Rezeptakel-Code kann nur geladene Gates innerhalb derselben Dimension verbinden; noch kein sicherer Server-Level-Transfer mit Exit-Schutz, Zustandsabgleich und persistenter Zielreferenz.
- Survival-Rezepte für Keystone Chest/Door/Trapdoor, akkurate Chest-TESR-3D-Animation, Redstone-/Explosions-/Serverneustart-/Multiplayer-Integrationen weiterhin nachzuweisen.
- Ein erfolgreicher Build ist nicht bewiesen, und ein reiner Python-Quellcodeprüfer ersetzt keine laufende Forge-Instanz.

**Checkpoint:** CP7 **Teil 1 implementiert (Chest/Door/Trapdoor), CP7 insgesamt PARTIAL**. Keine Release-JAR.
