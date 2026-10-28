# Ars Magica 2 – CP7 Spell-Sealed Door & Cross-Dimension Gateways v1.45

**Datum:** 28.10.2026 · **Ziel:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 · Mod-ID `arsmagicalegacy` · **Code-Version:** `1.5.0-restored.145`.

**Originalreferenz:** Vom Benutzer bereitgestellte `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Zusätzlich Originalquellen `Mithion/ArsMagica2` (BlockSpellSealedDoor, TileEntitySpellSealedDoor, ContainerSpellSealedDoor, TileEntityKeystoneRecepticle, BlocksCommonProxy) eingesehen und Historienrezepte mit `javap -c -p am2.defs.AMRecipes` aus dem **JAR-Bytecode** verifiziert.

## v1.39 – Spell-Sealed Door, vollständig als Java-Quellcode

`v139_cp7_spell_sealed_door.py` registriert einen echten `DoorBlock`, `EclipseSpellSealedDoorBlockEntity`, die Forge-Eventanbindung `EclipseSpellSealedDoorSpellListener` und eine Itemregistrierung. Wie in der Originalversion verfügt die Door über **4 Slots**:

- Slots 0–2: nicht konsumierte Ghost-Runen für die Zugangssicherung mit `EclipseKeystoneAccess`.
- Slot 3: ein echter `arsmagicalegacy:spell`-ItemStack.
- Bei Itemänderung liest die Door mithilfe von `ArsMagicaAPI.get().getSpellHelper().getSpell(stack)` und `ISpell.spellStack().parts()` die echte **geordnete Komponentenfolge** aus dem gespeicherten SpellItem. Keine beliebigen NBT-Strings oder clientseitig übermittelte Passwörter.
- Tatsächliche `SpellEvent.Cast.Component`-Events mit `BlockHitResult` auf genau die betroffene Door liefern die Komponenten nacheinander an den Server.
- **10-Tick-Timeout** zwischen Komponenten, Reset bei falscher Folge, **40-Tick-Öffnung** bei vollständig korrekter Reihenfolge, automatisches Schliessen.
- NBT akzeptiert keine gefälschte Handler-`Size`, maximal vier gültige Slots und einen echten SpellItem-Stack. Angelehnte Halbblock-Kontrolle; keine offene Door aufgrund eines abgelaufenen alten Ticks nach Neustart.

## v1.40 – Echtes Menü, Original-GUI und Permissions

`v140_cp7_spell_sealed_gui_security.py` ergänzt registriertes `EclipseSpellSealedDoorMenu` und Client-Screen: drei Ghost-Rune-Slots x62/80/98, y8, echter Spell-Slot x80/y48 und 36 Spielerinventarslots. Das ursprüngliche `astralBarrierGui.png` aus dem 1.10.2-Archiv wird übernommen, SHA256 **`512869ab9fb2f7f39445cbb2b9741e581e9f916cc6df7edbe61e1fb0153e5e4e`**. Chest/Door/Trapdoor/Spell-Sealed greifen auf denselben serverseitigen Keystone-Rechtevertrag zu. Unberechtigte Spieler können die Spell-Sealed Door nicht abbauen; das gespeicherte SpellItem droppt nur aus der unteren echten Türhälfte.

## v1.41 – Dimensionübergreifende Portale (ausdrückliche Erweiterung)

**Wichtig zur Originaltreue:** Im Original-`BlocksCommonProxy.getNextKeystonePortalLocation` wird mit `multidimensional=false` nur die aktuelle Dimension durchsucht. Bei `multidimensional=true` gibt der Originalcode einfach die Ausgangsposition zurück. Cross-Dimension war **keine funktionsfähige Originalmechanik**. Die folgende Funktion ist deshalb eine vom Benutzer ausdrücklich gewünschte **MC-1.20.1-Erweiterung**, keine historische 1:1-Kopie.

`v141_cp7_cross_dim_keystone_portals.py` implementiert `EclipseKeystoneGatewayIndex` als serverpersistent `SavedData` im Overworld-Speicher. Gates registrieren bei Aktivierung (und alle 20 Ticks bei laufender Aktivierung) ihre **Dimension, Position und Runencode**. Die bereits vorhandene Same-Dimension-Zielsuche bleibt zuerst aktiv. **Nur wenn in der gleichen Dimension kein Ziel existiert**, wird ein anderes geladenes ServerLevel mit aktivem Ziel und exakt übereinstimmendem **nichtleerem** Runencode gewählt.

Die Zielprüfung lädt keine fremden Chunks: `ServerChunkCache.hasChunk`, tatsächliches `BlockEntity`, aktive Quelle/Ziel, `validFrame`, Weltgrenze, betretbare Exitposition und Kollisionsprüfung. Spieler wechseln Dimension über `ServerPlayer.teleportTo(ServerLevel,...)`, normale Lebewesen über `Entity.changeDimension(ServerLevel)`, sofern sie Dimensionen wechseln können. Quellen-/Zielgate deaktivieren sich nach Transfer; die Kosten bleiben im Port bei 40 Etherium pro Transfer wie zuvor. Das Original spezifizierte **keinen** dimensionsübergreifenden Transferpreis.

## v1.42 / v1.45 – Forge-GameTests

**12 neue GameTests zusätzlich zu den 12 aus v1.33–v1.38**; jetzt **24 CP7-GameTests als echte Java-Quelltexte**:

- Spell-Sealed: vier gültige Inventarslots, richtige Komponentenfolge, falsche Reihenfolge, 11-Tick-Unterbrechung, Auto-Close nach 40 Ticks, NBT-Manipulation.
- Gateway-Index: Schlüssel 0 darf nicht cross-dimensional verbinden, Same-Dimension-Ziel bleibt ausgeschlossen, SaveData-Roundtrip.
- Sicherheit: Redstone öffnet die Spell-Sealed Door nicht, fremde Spieler können sie nicht abbauen, zerstörte Gate-Adressen werden gelöscht.

`test_v145_cp7_spell_gateway_source_gate.py` ergänzt Quelltext-/Ressourcenprüfungen. **Diese Gates sind bislang nur im Repository definiert und in die manuell startbaren Workflows eingebunden, nicht ausgeführt.**

## v1.43 / v1.44 – Rezepte und Lifecycle

Der 1.10.2-JAR-Bytecode bestätigt:

| Objekt | Original-Muster | Zutaten |
| --- | --- | --- |
| Keystone Chest | `WRW / WVW / WRW` | W Holzplanken (Tag `minecraft:planks`), R weisse Rune, V Vinteum Dust |
| Keystone Door | `PWP / RRR / PWP` | P Witchwood-Planken, W Magic Wall, R Blank Rune |
| Spell-Sealed Door | ` G  / SKS /  L ` | G Greater Focus, S Standard Focus, L Lesser Focus, K Keystone Door |

**Offen deklarierter Kompromiss:** Greater/Standard/Lesser Focus sind in der 1.20.1-Basis noch nicht registriert (CP8). Im Spell-Sealed-Crafting-Rezept stehen deshalb vorübergehend Vinteum Block / Purified Vinteum Dust / Vinteum Dust in denselben Fokuspositionen. Das ist **nicht originalgetreu** und muss in CP8 zurückgestellt werden. Der Keystone Trapdoor hat eine spielbare **neue Port-Rezeptvariante**, da ein historisches Shaped-Rezept dafür nicht verifiziert werden konnte.

Vanilla-`DoubleHighBlockItem` verhindert, dass die zwei neuen Tür-Items in Survival nur die untere Hälfte platzieren. Die Spell-Sealed Door verwirft normale Redstone-Nachbar-Öffnungslogik: Der korrekte Spell ist zwingend. Beim Abbauen eines Portals entfernt `v144` seine gespeicherte Adresse; dimensionswechselunfähige Entities verursachen keine Etherium-Ausgabe.

## Umsetzung und Release-Gates

| Bereich | Status |
| --- | --- |
| Keystone Chest, Door, Trapdoor, 3 Ghost-Runen & Zugangssicherung | ✅ Quellcode implementiert seit v1.33–1.38 |
| Spell-Sealed Door: SpellItem, Originalfolge, Timeout, Öffnung, GUI | ✅ Quellcode implementiert seit v1.39–1.40 |
| Cross-Dimension Gateway als sichere **Erweiterung** | ✅ Quellcode implementiert seit v1.41, v1.44 |
| Original-Keystone Chest-/Door-Crafting | ✅ Historisches Muster, Port-Zutaten |
| Spell-Sealed-Crafting mit originalen 3 Focus-Items | ⬜ CP8-Abhängigkeit |
| CP7 Forge GameTests | **24 definiert, 0 nachweislich ausgeführt** |
| Forge 47.4.10 / Java 17 Compile | ⬜ Nicht bestätigt |
| Echte Survival- und Zwei-Spieler-Multiplayer-Abnahme | ⬜ Offen |
| Finale JAR | ⬜ Wie vereinbart nicht gebaut |

**Checkpoint-Bewertung:** Die vom Benutzer zusätzlich angeforderten Hauptblöcke **Spell-Sealed Door und Cross-Dimension-Portale sind als Quellcode-Implementierung umgesetzt**. CP7 bleibt jedoch als Release-Checkpoint **PARTIAL**, bis der Build und die 24 GameTests tatsächlich erfolgreich sind. Eventuelle API-Drifts nach dem ersten vollständigen Forge-Compile sowie die Focus-Rezeptumstellung aus CP8 müssen nachgebessert werden.
