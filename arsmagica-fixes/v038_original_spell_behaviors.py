#!/usr/bin/env python3
"""AM2 original spell function parity v0.38, applied to the disposable Forge checkout.

Upstream: MinecraftschurliMods/Ars-Magica-Legacy version/1.20.1.
Behavior reference: ArsMagica2-1.10.2-1.5.1-19.jar javap bytecode.
Scope: original shape placement, Rune trigger counts, real Rune Procs stat,
AoE 2D block-plane processing, Binding/Toggle costs and safe lifecycle.
"""
from pathlib import Path
import json
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/v038_original_spell_behaviors.py arsmagica-upstream")
root = Path(sys.argv[1])
source = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
shapes = source / "common/spell/shape"
block = source / "common/block/spellrune"

def replace_one(path, before, after):
    data = path.read_text(encoding="utf-8")
    if data.count(before) != 1:
        raise RuntimeError(f"Unexpected source anchor {path}: {before[:115]!r} occurrences={data.count(before)}")
    path.write_text(data.replace(before, after, 1), encoding="utf-8")

def replace_method(path, start, end, replacement):
    data = path.read_text(encoding="utf-8")
    if data.count(start) != 1:
        raise RuntimeError(f"Method start missing/duplicated: {path}: {start}")
    left, rest = data.split(start, 1)
    if rest.count(end) < 1:
        raise RuntimeError(f"Method end not found: {path}")
    _, tail = rest.split(end, 1)
    path.write_text(left + replacement + end + tail, encoding="utf-8")

def append_before_final_brace(path, text):
    data = path.read_text(encoding="utf-8")
    if not data.rstrip().endswith("}"):
        raise RuntimeError(f"Class not properly terminated: {path}")
    head, tail = data.rsplit("}", 1)
    path.write_text(head + text + "}" + tail, encoding="utf-8")

# AM2: Rune-Procs is not cosmetic. This previously registered an empty modifier.
parts = source / "common/init/AMSpellParts.java"
original = parts.read_text(encoding="utf-8")
pattern = r'(RUNE_PROCS\s*=\s*SPELL_PARTS\.register\("rune_procs",\s*)GenericSpellModifier::new(\);)'
updated, count = re.subn(pattern,
    r'\1() -> new GenericSpellModifier().addStatModifier(SpellPartStats.PROCS, DefaultSpellPartStatModifier.COUNTING)\2',
    original)
if count != 1:
    raise RuntimeError("Could not wire Rune Procs to original PROCS stat")
parts.write_text(updated, encoding="utf-8")

# Original AM2 shape ordering: principum/start vs terminus/end.
end_shape_old = """    @Override
    public boolean needsPrecedingShape() {
        return true;
    }

    @Override
    public boolean isEndShape() {
        return true;
    }"""
start_shape_new = """    @Override
    public boolean needsToComeFirst() {
        return true;
    }"""
for shape in ["Rune", "Zone", "Wall"]:
    replace_one(shapes / (shape + ".java"), end_shape_old, start_shape_new)
append_before_final_brace(shapes / "Wave.java",
    "\n    @Override\n    public boolean needsToComeFirst() {\n        return true;\n    }\n")
for shape in ["Chain", "Beam", "Touch", "Self"]:
    replace_one(shapes / (shape + ".java"),
                "    public boolean needsToComeFirst() {\n        return true;\n    }",
                "    public boolean needsToComeFirst() {\n        return false;\n    }")
append_before_final_brace(shapes / "Channel.java",
    "\n    @Override\n    public boolean isEndShape() {\n        return true;\n    }\n\n"
    "    @Override\n    public boolean needsPrecedingShape() {\n        return true;\n    }\n")

# Original Rune: raytrace 8 blocks; place on top face; +PROCS raises
# number of activations. Never overwrite an existing block.
rune = shapes / "Rune.java"
replace_one(rune,
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellPartStats;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;")
rune_source = rune.read_text(encoding="utf-8")
start = "    @Override\n    public SpellCastResult invoke("
end = "    @Override\n    public boolean needsToComeFirst()"
if rune_source.count(start) != 1 or rune_source.count(end) != 1:
    raise RuntimeError("Rune method boundaries changed")
prefix, rest = rune_source.split(start, 1)
_, suffix = rest.split(end, 1)
rune_impl = """    public Rune() {
        super(SpellPartStats.PROCS, SpellPartStats.TARGET_NON_SOLID);
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, Level level,
                                  List<ISpellModifier> modifiers, @Nullable HitResult hit,
                                  int ticksUsed, int index, boolean awardXp) {
        var helper = ArsMagicaAPI.get().getSpellHelper();
        HitResult target = helper.trace(caster, level, 8, true,
                helper.getModifiedStat(0, SpellPartStats.TARGET_NON_SOLID,
                        modifiers, spell, caster, hit, index) > 0);
        if (!(target instanceof BlockHitResult blockHit)) return SpellCastResult.EFFECT_FAILED;
        BlockPos pos = blockHit.getBlockPos().above();
        if (!level.getBlockState(pos).canBeReplaced()) return SpellCastResult.EFFECT_FAILED;
        if (level.isClientSide()) return SpellCastResult.SUCCESS;
        BlockState state = AMBlocks.SPELL_RUNE.get().defaultBlockState()
                .setValue(SpellRuneBlock.FACE, Direction.DOWN);
        if (!level.setBlock(pos, state, Block.UPDATE_ALL)) return SpellCastResult.EFFECT_FAILED;
        if (!(level.getBlockEntity(pos) instanceof SpellRuneBlockEntity rune)) {
            level.removeBlock(pos, false);
            return SpellCastResult.EFFECT_FAILED;
        }
        float procValue = helper.getModifiedStat(1, SpellPartStats.PROCS, modifiers,
                spell, caster, target, index);
        int triggers = Float.isFinite(procValue)
                ? Math.max(1, Math.min(16, (int) procValue)) : 1;
        rune.setSpell(spell, caster, index, awardXp, triggers);
        return SpellCastResult.SUCCESS;
    }

    @Override
    public boolean needsToComeFirst()"""
rune.write_text(prefix + rune_impl + suffix, encoding="utf-8")

# Rune storage: save remaining charges, ignore caster (original "placedByName"),
# safely restore the caster and guard corrupt/empty NBT.
be = block / "SpellRuneBlockEntity.java"
replace_one(be,
    "    private Boolean awardXp;",
    "    private Boolean awardXp;\n"
    "    public static final String TRIGGERS_KEY = ArsMagicaAPI.MOD_ID + \":rune_triggers\";\n"
    "    private int remainingTriggers = 1;")
replace_one(be,
    "        pTag.put(SPELL_KEY, ISpell.CODEC.encodeStart(NbtOps.INSTANCE, spell).getOrThrow(false, ArsMagicaLegacy.LOGGER::warn));",
    "        if (spell != null)\n"
    "            pTag.put(SPELL_KEY, ISpell.CODEC.encodeStart(NbtOps.INSTANCE, spell).getOrThrow(false, ArsMagicaLegacy.LOGGER::warn));\n"
    "        pTag.putInt(TRIGGERS_KEY, remainingTriggers);")
replace_one(be,
    "    public void load(CompoundTag pTag) {\n",
    "    public void load(CompoundTag pTag) {\n"
    "        remainingTriggers = pTag.contains(TRIGGERS_KEY, 3)\n"
    "                ? Math.max(1, Math.min(16, pTag.getInt(TRIGGERS_KEY))) : 1;\n"
    "        caster = null;\n        casterId = null;\n        index = null;\n        spell = null;\n        awardXp = false;\n")
replace_one(be,
    "        if (spell == null || caster == null) return;",
    "        if (level.isClientSide() || spell == null || caster == null || index == null\n"
    "                || remainingTriggers <= 0 || entity.getUUID().equals(caster.getUUID())) return;")
replace_one(be,
    "new EntityHitResult(entity), 0, index, awardXp);",
    "new EntityHitResult(entity), 0, index, Boolean.TRUE.equals(awardXp));")
replace_one(be,
    "new BlockHitResult(entity.position(), direction, pos, false), 0, index, awardXp);",
    "new BlockHitResult(entity.position(), direction, pos, false), 0, index, Boolean.TRUE.equals(awardXp));")
replace_one(be,
    """        if (r1.isSuccess() || r2.isSuccess()) {
            level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
        }""",
    """        if (r1.isSuccess() || r2.isSuccess()) {
            remainingTriggers--;
            if (remainingTriggers <= 0) {
                level.setBlock(pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
            } else {
                setChanged();
            }
        }""")
be_source = be.read_text(encoding="utf-8")
anchor = """    public void setSpell(ISpell spell, LivingEntity caster, int index, boolean awardXp) {
        this.spell = spell;"""
if be_source.count(anchor) != 1:
    raise RuntimeError("Rune setSpell signature changed")
be_source = be_source.replace(anchor,
    """    public void setSpell(ISpell spell, LivingEntity caster, int index, boolean awardXp) {
        setSpell(spell, caster, index, awardXp, 1);
    }

    public void setSpell(ISpell spell, LivingEntity caster, int index, boolean awardXp, int charges) {
        remainingTriggers = Math.max(1, Math.min(16, charges));
        this.spell = spell;""", 1)
replace_end = "        this.awardXp = awardXp;\n    }\n}"
if be_source.count(replace_end) != 1:
    raise RuntimeError("Rune setChanged insertion anchor changed")
be_source = be_source.replace(replace_end,
                              "        this.awardXp = awardXp;\n        setChanged();\n    }\n}", 1)
be.write_text(be_source, encoding="utf-8")

# Avoid a client-rare NPE when entityInside runs for a Rune whose tile
# has not materialized; only run authoritative casts server-side.
rune_block = block / "SpellRuneBlock.java"
replace_one(rune_block,
    "            ((SpellRuneBlockEntity) pLevel.getBlockEntity(pPos)).collide(pLevel, pPos, pEntity, pState.getValue(FACE));",
    "            if (pLevel.getBlockEntity(pPos) instanceof SpellRuneBlockEntity rune)\n"
    "                rune.collide(pLevel, pPos, pEntity, pState.getValue(FACE));")

# Original AoE uses an oriented TWO-dimensional face plane on blocks. The
# v0.37 port invoked every point on the same plane (2R+1) extra times and
# skipped all blocks whenever it hit one entity. Both affect real gameplay.
aoe = shapes / "AoE.java"
aoe_src = aoe.read_text(encoding="utf-8")
method_marker = "    @Override\n    public SpellCastResult invoke("
next_marker = "    @Override\n    public boolean needsPrecedingShape()"
if aoe_src.count(method_marker) != 1 or aoe_src.count(next_marker) != 1:
    raise RuntimeError("AoE method boundary changed")
prefix, rest = aoe_src.split(method_marker, 1)
_, suffix = rest.split(next_marker, 1)
aoe_impl = """    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, Level level,
                                  List<ISpellModifier> modifiers, @Nullable HitResult hit,
                                  int ticksUsed, int index, boolean awardXp) {
        if (hit == null) return SpellCastResult.EFFECT_FAILED;
        var helper = ArsMagicaAPI.get().getSpellHelper();
        float configuredRadius = helper.getModifiedStat(1, SpellPartStats.SIZE,
                modifiers, spell, caster, hit, index);
        if (!Float.isFinite(configuredRadius) || configuredRadius < 0)
            return SpellCastResult.EFFECT_FAILED;
        float radius = Math.min(configuredRadius, 16); // protect server from enormous spell loops
        boolean applied = false;
        java.util.Set<Entity> seen = new java.util.HashSet<>();
        for (Entity target : level.getEntities(caster,
                AABB.ofSize(hit.getLocation(), radius * 2, radius * 2, radius * 2))) {
            if (target == caster || target instanceof ItemEntity || target instanceof Projectile) continue;
            if (target instanceof PartEntity<?> part && part.getParent() != null)
                target = part.getParent();
            if (target == caster || !seen.add(target)) continue;
            if (helper.invoke(spell, caster, null, level,
                    new EntityHitResult(target), ticksUsed, index, awardXp).isSuccess())
                applied = true;
        }
        if (hit instanceof BlockHitResult blockHit) {
            BlockPos origin = blockHit.getBlockPos();
            Direction facing = blockHit.getDirection();
            int r = net.minecraft.util.Mth.floor(radius);
            for (int a = -r; a <= r; a++) {
                for (int b = -r; b <= r; b++) {
                    BlockPos pos = switch (facing.getAxis()) {
                        case X -> origin.offset(0, a, b);
                        case Y -> origin.offset(a, 0, b);
                        case Z -> origin.offset(a, b, 0);
                    };
                    if (level.getBlockState(pos).isAir()) continue;
                    BlockHitResult adjusted = new BlockHitResult(
                            net.minecraft.world.phys.Vec3.atCenterOf(pos), facing, pos, false);
                    if (helper.invoke(spell, caster, null, level, adjusted,
                            ticksUsed, index, awardXp).isSuccess())
                        applied = true;
                }
            }
        }
        return applied ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;
    }

"""
aoe.write_text(prefix + aoe_impl + next_marker + suffix, encoding="utf-8")

# Original AM2 costs are shape multipliers (not arbitrary flat costs).
spell_data = root / "src/main/generated/data/arsmagicalegacy/spell_parts"
for name, old_multiplier in {"binding": 1.0, "toggle": 0.7}.items():
    file = spell_data / (name + ".json")
    data = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(data.get("manaCost"), (int, float)):
        raise RuntimeError(f"Missing mana cost: {file}")
    print(f"Restored {name} multiplier: {data['manaCost']} -> {old_multiplier}")
    data["manaCost"] = old_multiplier
    file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

properties = root / "gradle.properties"
replace_one(properties, "mod_version=1.5.0-restored.37",
            "mod_version=1.5.0-restored.38")
print("Original rune, Rune Procs, AoE and shape constraints restored in v0.38.")
