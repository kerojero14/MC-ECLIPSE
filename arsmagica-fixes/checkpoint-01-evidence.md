# CP1 – Inscription Table spell recipe output: v0.70 evidence

## References

- Original AM2 1.10.2 user JAR: SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.
- Original 1.10.2 classes: `am2/gui/GuiInscriptionTable.class`, `am2/container/ContainerInscriptionTable.class`, `am2/container/slot/SlotInscriptionTable.class`, `am2/blocks/tileentity/TileEntityInscriptionTable.class`.
- Modern upstream: `MinecraftschurliMods/Ars-Magica-Legacy` branch `version/1.20.1`, source files in `common/block/inscriptiontable`, `client/gui/inscriptiontable`, and `network`.
- Previous restoration: v0.69 PR #36; this change: v0.70 PR #38.

## Actual observed source defects

1. Vanilla 1.20.1 `InscriptionTableMenu.quickMoveStack` moved the original input `ItemStack` on Shift-click, bypassing the slot's recipe-writing `tryRemove` hook. Valid inscriptions could therefore yield an unchanged Book & Quill.
2. The client `InscriptionTableScreen` transmitted its current grammar primarily on close and slot-change callbacks, not immediately when the recipe's last part was dropped or before a book-slot click. This could leave the server with an earlier inscription when extracting the book.
3. A null `spellRecipe` in the prior slot removal path could cause `saveRecipe` to return an empty `Optional`, preventing book retrieval.
4. Recipe sync and Creative-mode direct spell creation packets did not verify the active table/menu pairing, and Creative-mode creation was not rejected on the server.

## v0.70 implementation

- `v070_inscription_table_crafting.py`: exact-anchored modifications to the inscription screen, menu, block entity and two network packets, version bump to `1.5.0-restored.70`.
- `test_v070_inscription_table_crafting.py`: regression checks for normal output guards, Shift-click writing/atomic removal, block entity persistence, early sync, legitimate Creative-only creation and active menu validation.
- Both Forge workflows execute the patch and checks after v0.69 and before Java 17 parser / Gradle tasks.
- 14 of 14 exact script insertion anchors independently matched official 1.20.1 upstream sources during preparation.

## CP1 acceptance still REQUIRED before DONE

- [ ] GitHub Actions merged upstream source compilation / Forge build succeeds on PR #38 head.
- [ ] Survival: unlock learned shape and component in Oculus, place at least one of each in inscription grammar, insert Book & Quill, remove normally; receive exactly one named Spell Recipe with correct components.
- [ ] Survival: repeat with Shift-click; no lost input and no duplication.
- [ ] Incomplete grammar and empty book: retrieve the original Book & Quill without producing an invalid spell.
- [ ] Recipe from Inscription Table works on Lectern and Crafting Altar; supplied Etherium / reagents consumed; resulting Spell casts.
- [ ] Save/reload block/world keeps input and spell definition.
- [ ] Two real connected players; ownership / open-menu guards and reconnect tested.

**Status:** PARTIAL. Static source audit is not proof of complete gameplay or multiplayer parity.
