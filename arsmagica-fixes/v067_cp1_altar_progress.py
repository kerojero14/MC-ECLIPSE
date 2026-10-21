#!/usr/bin/env python3
"""v0.67 CP1: persist every completed altar recipe stage, plus Oculus hint.

Source: original AM2 multi-stage altar and v0.36/v0.46 restoration overlay.
Known bug: consumeTick() saved/synced a returned partial ingredient but could
drop a *fully consumed* head stage without marking its BlockEntity changed.
A world save immediately after consumption could resurrect that reagent.
Use try/finally for every return/abort path, including the finish parchment
and book/lever abort cases. Do not change original reagent or etherium cost.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v067_cp1_altar_progress.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

altar=base/"common/block/altar/AltarCoreBlockEntity.java"
s=altar.read_text(encoding="utf-8")
def method_bounds(source,signature):
    if source.count(signature)!=1:raise RuntimeError("v0.67 altar method count for "+signature)
    start=source.index(signature)
    b=source.index("{",start+len(signature))
    depth=1;end=b+1
    while depth and end<len(source):
        depth+=(source[end]=="{")-(source[end]=="}")
        end+=1
    if depth:raise RuntimeError("v0.67 source method unbalanced")
    return b,end

sig="    void consumeTick()"
b,end=method_bounds(s,sig)
original=s[b+1:end-1]
if "level.isClientSide()" not in original or "recipe" not in original:
    raise RuntimeError("v0.67 expects CP1 v0.46 server-only altar consumption")
if "EclipseAltarBookLock.matches" not in s:
    raise RuntimeError("v0.67 cannot find existing altar book-lock protections")
if "eclipseCraftingBook" not in s or "eclipseRuneStarted" not in s:
    raise RuntimeError("v0.67 cannot find original runes/parchment lifecycle")

# A pre/post ingredient queue snapshot additionally catches partial-stage
# resource consumption (IngredientSpellIngredient and EtheriumSpellIngredient
# are records with immutable stage descriptors), not merely queue length.
newbody="""
        final java.util.List<ISpellIngredient> beforeStages =
                recipe == null ? null : new ArrayList<>(recipe);
        final boolean beforeCrafting = isCrafting;
        final boolean beforeStartRune = eclipseRuneStarted;
        final int beforeRequiredPower = requiredPower;
        final ItemStack beforeBook = eclipseCraftingBook.copy();
        try {
"""+original+"""
        } finally {
            // Item/etherium consumption can fully pop a stage and return
            // null from ISpellIngredient.consume(). Legacy code only saved
            // the *non-null* partial remainder. A fully completed stage
            // must be persisted as well, especially before a world save,
            // chunk unload, or Minecraft server shutdown.
            if (getLevel() != null && !getLevel().isClientSide()
                    && (!java.util.Objects.equals(beforeStages,
                            recipe == null ? null : new ArrayList<>(recipe))
                        || beforeCrafting != isCrafting
                        || beforeStartRune != eclipseRuneStarted
                        || beforeRequiredPower != requiredPower
                        || !ItemStack.isSameItemSameTags(beforeBook,eclipseCraftingBook))) {
                setChanged();
                sync();
            }
        }
    """
s=s[:b+1]+newbody+s[end-1:]
altar.write_text(s,encoding="utf-8")

# The Oculus block must remain locked for players without magic progression.
# Explain the actual progression prerequisite; do not bypass the check.
occulus=base/"common/block/OcculusBlock.java"
s=occulus.read_text(encoding="utf-8")
old="""                pPlayer.sendSystemMessage(Component.translatable(TranslationConstants.PREVENT_BLOCK));"""
new="""                pPlayer.sendSystemMessage(Component.translatable(TranslationConstants.PREVENT_BLOCK));
                pPlayer.sendSystemMessage(Component.literal(
                        "Craft the Arcane Compendium at a crafting table to unlock magic and the Occulus."));"""
if s.count(old)!=1:raise RuntimeError("v0.67 Oculus no-magic message hook mismatch")
s=s.replace(old,new,1)
occulus.write_text(s,encoding="utf-8")

props=root/"gradle.properties"
p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.66")!=1:
    raise RuntimeError("v0.67 must stack on restored.66")
props.write_text(p.replace("mod_version=1.5.0-restored.66","mod_version=1.5.0-restored.67"),encoding="utf-8")
print("PASS v0.67 altar persists completed/partially consumed stages; Oculus explains Arcane Compendium prerequisite")
