# Ars Magica 2 – CP7 Keystone & Spell-Sealed Doors – v1.43

**Stand:** 28. Oktober 2026 · Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy` · Source-Version `1.5.0-restored.143`.

## Originalgrundlage

Quellabgleich mit `ArsMagica2-1.10.2-1.5.1-19.jar` (SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`) und dem öffentlichen Mithion/ArsMagica2-Originalcode, vor allem `TileEntitySpellSealedDoor`, `ContainerSpellSealedDoor`, `BlockSpellSealedDoor`, `TileEntityKeystoneRecepticle`, `BlockKeystoneReceptacle` und `AMRecipes`.

Die Original-`SpellSealedDoor` benötigt **drei Ghost-Runen + ein echtes Spell-Item**, öffnet nach vollständig korrekter **geordneter Komponentensequenz innerhalb von zehn Ticks** und schliesst nach **40 Ticks**. Die GUI verwendet historisch `astralBarrierGui.png`. Der Zugang wird durch den passenden Keystone an beliebiger Stelle im Inventar gewährt.

**Präzisierung Originalvertrag:** Der originale `getNextKeystonePortalLocation(...,false,...)`-Aufruf ist ein **Same-Dimension-Verzeichnis**. Die 1.20.1-Dimensionserweiterung wird daher ausdrücklich als **neue, sichere CP7-Funktion** gekennzeichnet und NICHT fälschlich als vorhandene 1.10.2-Mechanik ausgegeben.

## v1.39 – Spell-Sealed Door: echte Spielmechanik

Patch `v139_cp7_spell_sealed_door.py` registriert die DoubleHigh-`EclipseSpellSealedDoorBlock` + BlockEntity, genuine `SpellEvent.Cast.Component`-Listener und vier serverseitige Slots: 0–2 Ghost-Rune und Slot 3 ein tatsächliches `AMItems.SPELL`. Die Software ermittelt die Reihenfolge ausschliesslich aus der gültigen, im Item gespeicherten `SpellStack`-Komponentenliste, nicht aus einem vom Client gesendeten String oder beliebigen Fake-Item.

Die Eingabefolge wird nach zehn Ticks verworfen, falsche Komponenten setzen sie zurück, und eine richtige Folge öffnet den DoorBlock für 40 Ticks. Der BlockEntity-Ticker schliesst die Tür danach. Nach Server-Neustart bleibt kein frei offener, möglicherweise noch nie abgelaufener Countdown zurück. Die Tür lässt sich weder durch normales Rechtsklicken noch durch Redstone am echten Spell-Funktionsvertrag vorbei öffnen. Bei echtem Abbau wird nur Slot 3 (der reale Zauber) gedroppt, nicht drei kopierte Ghost-Runen.

## v1.40 – Original-GUI und Berechtigungsprüfung

Patch `v140_cp7_spell_sealed_gui_security.py` registriert das originale GUI-Muster mit drei Ghost-Rune-Slots an x62/80/98 y8, einem echten Spell-Slot an x80 y48, 36 Player-Inventory-Slots und dem archivierten Original-Sprite `astralBarrierGui.png`. Sneak-Rechtsklick öffnet nur für zugangsberechtigte Spieler das Menü; ein entfernter Schlüssel invalidiert sofort das offene Menü. Die Forge-`BlockEvent.BreakEvent`-Kontrolle verhindert das unerlaubte Abbauen der Spell-Sealed Door am oberen **und** unteren Türteil. NBT wird nur mit vier validierten Slots geladen.

## v1.41 – dimensionsübergreifende Keystone-Portale

**Aktiver Workflow-Patch:** `v141_cp7_cross_dim_keystone_portals.py`.

Serverglobales `EclipseKeystoneGatewayIndex`-`SavedData` speichert Dimension (`ResourceKey<Level>`), Position und ursprünglichen nichtleeren Drei-Runen-Code pro aktivem Gate. Maximal 4096 Einträge, gültige Server-Dimension-IDs und keine neuen Chunk-Ladevorgänge bei der Zielsuche. Geladene Gegenportale werden unmittelbar gegen echten BlockEntity-Status, exakt passenden Runencode und gültigen Rahmen geprüft. Die bisherige Verbindung **innerhalb derselben Dimension bleibt zuerst erhalten**. Erst wenn sie keine passende Zielverbindung findet, darf ein Gate mit **nichtleerem** Runencode ein aktives Gegenportal in einer anderen Dimension benutzen.

Ein Dimensionswechsel wird aus Sicherheitsgründen auf `ServerPlayer` beschränkt (keine unerwarteten Nether-Portal-Spawns oder Teleporter-Skalierung bei Mobs). Er erfordert passende Zugriffsrechte an beiden Portalen, vorhandene/geladene Zielchunks, Weltgrenze, freien Ausgangsblock/Spielerkollisionsraum und Etherium-Kosten. Bei erfolgreichem Wechsel werden beide Gate-Zustände deaktiviert und Indexeinträge entfernt. Auch die Same-Dimension-Route prüft jetzt beide Zugangsschlösser, damit ein gesicherter Gateway nicht durch Hindurchlaufen umgangen werden kann.

**Hinweis:** `v141_cp7_cross_dimension_keystone.py` ist ein nicht verwendeter **alternativer** Konzeptpatch. Er darf nicht mit dem aktiven `v141_cp7_cross_dim_keystone_portals.py` kombiniert werden. Beide GitHub-Workflows führen ausschliesslich die zweite Variante aus.

## v1.42 – Tests

Neun neue Java-Forge-GameTests `EclipseCP7SpellSealedDoorGameTests` und `EclipseCP7CrossDimensionIndexGameTests` definiert: echte Spell-Item-Validierung, richtige/falsche Komponentensequenz, 10-Tick-Fenster, 40-Tick-Auto-Close, NBT-Abwehr, unverschlüsselten Gate-Zugriff abweisen, Same-Dimension nicht als Cross-Dimension-Ziel wählen und `SavedData`-Roundtrip.

Zusammen mit v1.35/v1.38 bestehen damit **21 neue CP7-Forge-GameTest-Methoden als Quellcode**. Bisher ist **keine davon nachweislich ausgeführt**. Insbesondere eine echte Reise Overworld ↔ Nether auf einem Mehrspieler-Server ist noch **nicht** bestätigt.

## v1.43 – Survival-Crafting

Original-Rezepte aus dem Bytecode von `am2.defs.AMRecipes`:

- **Keystone Chest:** `WRW / WVW / WRW`, W=Planks-TAG, R=weisse Rune, V=Vinteum Dust.
- **Keystone Door:** `PWP / RRR / PWP`, P=Witchwood Planks, W=Magic Wall, R=Blank Rune.
- **Spell-Sealed Door:** ` G  / SKS /  L ` mit G=Greater Focus, S=Standard Focus, L=Lesser Focus und K=Keystone Door; die drei alten Focus-Tiers sind im 1.20.1-Upstream noch **nicht registriert**. Das aktuelle Rezept verwendet ausdrücklich als **Übergangslösung** Vinteum Block, Purified Vinteum Dust und Vinteum Dust; bei CP8 werden diese durch echte Focus-Items ersetzt.
- **Keystone Trapdoor:** ein zusätzliches, nicht historisch belegtes Port-Rezept, damit sie im Survival hergestellt werden kann.

Keystone Door und Spell-Sealed Door benutzen nun `DoubleHighBlockItem`, sodass beim Platzieren beide Türhälften entstehen und kein oberer Block verloren geht. Die Source-Prüfung bestätigt genau einen `neighborChanged`-Schutz der Spell-Sealed Door.

## V1.44 – statische Source-Gate-Prüfungen

`test_v144_cp7_spell_portal_source_gate.py` prüft die tatsächlich gepatchten Java-Klassen und Quell-Ressourcen: Registrierungen, Server-Spell-Listener, 3+1 Slots, Timings, Lock-Rechte, Cross-Dimension-Verzeichnis, Validierung, sichere Spielerteleports, Rezeptpattern, Türitems und die 21 definierten Tests. Sie schreibt `cp7_v144_source_evidence.json` mit transparenten Feldern zu Build, Test-Ausführung, Survival und Release-Freigabe. Sie ist **kein Ersatz** für einen Java-Compiler oder Spieltest.

## Abnahme / verbleibende Risiken

**CP7 Kernimplementierung als Source vorhanden. CP7 Release-Abnahme offen.**

- Kein nachgewiesener erfolgreicher Forge-47.4.10-/Java17-Build auf dem aktuellen Stand.
- Die **21** CP7-GameTests sind definiert, aber **0 ausgeführt**. Insbesondere fehlt ein echter Multiplayer-Overworld/Nether-Transfer mit Neustart, Server-Berechtigungen, Portal-Exit-Check und Verbindungsrückkehr.
- Originalgetreue Focus-Stufen für die Spell-Sealed-Rezeptur erst in CP8.
- Originale Chest-TESR/3D-Animationen, Quest-/JEI-Integration und Redstone-/Explosions-Sonderfälle stehen weiterhin zur finalen Paritätsprüfung an.
- Keine Release-JAR erstellt (gemäss Projektvereinbarung erst ganz am Ende).

**Statusvorschlag:** CP7 **SOURCE-CORE IMPLEMENTED**, aber **kein grünes Abnahme-Häkchen für einen erfolgreich spielgetesteten Forge-Release**.
