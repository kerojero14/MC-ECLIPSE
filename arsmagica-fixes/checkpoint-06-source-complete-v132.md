# CP6 – Implementierungsabschluss v1.32

**Stand:** 27. Oktober 2026 · Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy` · Zielversion `1.5.0-restored.132`

## ✅ Implementierung: CP6-Quellcode abgeschlossen

Die historische Referenz ist die vom Benutzer gelieferte `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`, insbesondere `EntityFlicker`, `ModelFlicker`, `RenderFlicker`, die 13 `FlickerOperator*` und deren `getMask`-Methoden. Die Jar-Texturen wurden zusätzlich bytegenau mit dem öffentlichen Mithion-Quellrepository abgeglichen.

### v1.28 – originale Flicker-KI portiert

- Servergesteuerte Zielflug-Navigation statt nur zufälligem Wackeln: Luft-Flicker bevorzugen Höhe über Gelände, Earth in Bodennähe, Water Wasservolumen, alle anderen mittlere Flughöhen.
- Vorrangige Suche nach echten Flicker Lures in geladenen Chunks im Umkreis von fünf Blöcken.
- Ursprünglicher 200-Tick/10%-Zielflug-Neuwahlzyklus, Richtung/Pitch und Fluggeschwindigkeit von bis zu 0,2 Block/Tick; Bounds und Kollisionen gegen Wanddurchdringen.
- Spieler im Fünf-Block-Radius lösen nach 100 Ticks einen Fluchtzustand und nach 10 serverseitigen Flick-Ticks das Verschwinden aus. Historisches Rüstungs-NBT `AMArmorProperties.armorEffects` mit Preset `fl_lure` erlaubt, sich ohne Flucht zu nähern.
- AM2-naher Abend-Despawn im Weltzeitfenster 18500–18600; Schadenskontakt bewirkt ein magisches Verschwinden; benutzter voller Jar lässt den Flicker ebenfalls verschwinden, statt einen zweiten gefüllten Jar zu erzeugen.
- Synchronisierte Affinität, Flee-State und Flight-Style, gespeichert in NBT; Affinitätspartikel und sicherer Flugziel-Roundtrip ohne Chunk-Force-Loads.

### v1.29 – vollständiger historischer 3D-Körper und Animation

- Ein wirklich registriertes `ModelLayerLocation`, `EclipseFlickerModel`, `MobRenderer` statt des vorherigen Billboard-Sprites.
- Alle sieben historischen Modellteile aus `ModelFlicker`: Body (3³), Head (5×4×5), linker/rechter Arm (1×4×1), LegBase (1×2×1), zwei Hörner (je 1×2×1).
- 64×32 Originaltextur, originaler 50%-Modellmaßstab und Affinitätsfärbung über die echte ModelPart-Renderingpipeline.
- Neue zeitabhängige Arm-, Schwebe-, Kopf-, Aufstiegs-, Sinkflug- und Fluchtbewegungen. Es handelt sich um eine auf die 1.20.1-Modellpipeline übertragene Animation; keine 1:1-Übernahme der alten OpenGL-Fixed-Function-Aufrufe.

### v1.30 – historische Affinitätsmasken und Spezialboni

Alle 13 Masken aus den Original-`getMask()`-Methoden sind in `EclipseFlickerAffinityRules` hinterlegt, einschließlich:
- Item Transport: Air
- Light: Fire, Lightning
- Interdiction: Air, Arcane
- Butchery: Fire, Life
- Containment: Air, Ender
- Felled Oak: Nature, Lightning
- Fishing: Water, Nature
- Flat Lands: Earth, Ice
- Gentle Rains: Water
- Moonstone Attractor: Lightning, Arcane, Earth
- Nature's Bounty: Nature, Water, Life
- Packed Earth: Earth
- Progeny: Life

**Tatsächlich mit der Laufzeitfunktion verdrahtet:** Ice-Jars erhöhen den Containment-Radius pro benachbartem Jar von 6 um +1, Water-Jars aktivieren bei Nature's Bounty zusätzlich den kostenfreien Gentle-Rains-Operator. Bereits vorhandene Lightning-Jars beeinflussen die historischen Operatorintervalle. Die Originalformel für Arcane (+32 transportierbare Items pro Jar, Basis 1) ist als gesonderte Referenzfunktion hinterlegt, **noch nicht in die reale Item-Transfer-Schleife integriert**. Es wird daher nicht behauptet, dass jeder historisch mögliche Jar-Bonus schon vollständige Spielparität besitzt. Alle zehn gefüllten Jar-Varianten sind für Creative-Tests hinzugefügt.

### v1.31 – vollständige Original-Jar-Animation

- Originale 16×256 `flickerjar_bottle.png`: **16 Frames, frametime 2**; SHA256 `14a12491755b6e98961655435f3468e778b3dd0a94b4aeb7c3b39800d06f52e1`.
- Originale 16×144 `flickerjar_flicker.png`: **9 Frames, frametime 1**; SHA256 `8471924f79e6e1ba9f5b47558f4e094e99d340db618bee532cb70807b4e4cff7`.
- Die originalen PNGs und neuen Minecraft-`.png.mcmeta`-Animationen werden vom Source-Patch bytegeprüft installiert. Die Jar-Modelle verweisen nun auf **vollständige Atlanten statt nur Einzelbilder**.

### v1.32 – zusätzliche Forge-GameTests und v1.33 Source-Gate

- Sechs neue Forge-GameTests als Java-Quellcode: 13 Originalmasken, zweimal Ice-Radius, Water-Bounty-Rains, Arcane-Formel, Entity-Affinitäts-NBT/Flight-State, ungültige Affinitätsablehnung.
- **Insgesamt 40 CP6-Forge-GameTest-Methoden definiert.** Ausführung weiterhin Null.
- `test_v133_cp6_implementation_gate.py` prüft die zentrale Modell-/Registrierungs-/KI-Verkabelung, beide Original-Sprite-SHA256, 13 Masken, Ice-/Water-Wirksamkeit im Quellcode und alle vorbereiteten Tests.
- Die ältere, konkurrierende 1.13–1.19-Patchreihe wird in beiden Workflows bewusst nicht angewendet: Keine doppelten Registrierungen.
- Die aktiven Patchskripte reichen konsistent bis 1.32, das abschließende Gate prüft 1.32. Es wird keine JAR veröffentlicht.

## 🔒 Unterschied zwischen Implementierung und Abnahme

**CP6-Implementierung: ✅ abgeschlossen für den vereinbarten Wiederherstellungsumfang.**

**CP6-Release-/Spielabnahme: ⬜ offen.** Es gibt noch keinen als erfolgreich bestätigten aktuellen Java-17-/Forge-47.4.10-Compile, GameTestServer-Lauf, geladenen und ungeladenen Chunktest, dedizierten Server-Neustart oder Zwei-Spieler-Survival-Test.

Bis diese Tests bestanden sind, ist der Code **kein nachgewiesener stabiler Release**. Außerdem sind ein paar Detailparitäten der alten Marker-Routen, Lure-Power-Typ-Priorisierung und aller spezifischen Affinitätsboni weiterhin potenzielle Nachbesserungen im gemeinsamen Release-Gate. Die finale JAR entsteht wie vereinbart erst danach.

**Version (Source):** `1.5.0-restored.132`, **CP6 Implementierung ✅ / CP6 Runtime-Abnahme ⬜**.
