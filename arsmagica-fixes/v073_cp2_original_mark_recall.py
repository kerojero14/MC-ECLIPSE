#!/usr/bin/env python3
"""CP2 v0.73: restore original Mark -> Recall cross-spell mechanism from AM2 1.10.2.

User's original SHA-256 0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006:
Mark: 5 mana, red rune + empty map, block marks caster's location
targeted entity toggles mark off/on; Recall reads *caster's* mark and
teleports living target only in same dimension.

AM2 does not place mark in individual spell ItemStacks. Preserve modern
v0.43 legacy item-NBT Recall as fallback for backward compatibility.
"""
import json
import sys
from pathlib import Path
import struct,zlib
if len(sys.argv)!=2:raise SystemExit("Usage: v073_cp2_mark_recall.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
asset=root/"src/main/generated"
def once(file,before,after):
    s=file.read_text(encoding="utf-8")
    if s.count(before)!=1:raise RuntimeError(f"CP2 v0.73 upstream drift in {file}: {s.count(before)} {before[:100]!r}")
    file.write_text(s.replace(before,after,1),encoding="utf-8")

path=src/"common/spell/component/EclipseOriginalMark.java"
if path.exists():raise RuntimeError("Original Mark already implemented; review before overwriting")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original 1.10.2 Mark: caster-bound shared way-point, not spell item NBT.
 * Recall reads this mark. PersistentPlayer tag survives player cloning/death;
 * ordinary entities store it in persistent Forge data.
 */
public final class EclipseOriginalMark extends AbstractComponent {
    private static final String MARK = ArsMagicaAPI.MOD_ID + ":original_mark";
    private static final String X = ArsMagicaAPI.MOD_ID + ":recall_pos_x";
    private static final String Y = ArsMagicaAPI.MOD_ID + ":recall_pos_y";
    private static final String Z = ArsMagicaAPI.MOD_ID + ":recall_pos_z";
    private static final String DIM = ArsMagicaAPI.MOD_ID + ":recall_dimension";

    private static CompoundTag markHolder(LivingEntity caster) {
        CompoundTag root=caster.getPersistentData();
        return caster instanceof Player ? root.getCompound(Player.PERSISTED_NBT_TAG) : root;
    }
    private static void updateHolder(LivingEntity caster,CompoundTag holder) {
        if(caster instanceof Player) caster.getPersistentData().put(Player.PERSISTED_NBT_TAG,holder);
    }
    public static @Nullable CompoundTag getMark(LivingEntity caster) {
        CompoundTag holder=markHolder(caster);
        if(!holder.contains(MARK,10)) return null;
        CompoundTag mark=holder.getCompound(MARK);
        if(!mark.contains(DIM,8) || !mark.contains(X,99)
            || !mark.contains(Y,99) || !mark.contains(Z,99)) return null;
        return mark.copy();
    }
    public static void setMark(LivingEntity caster,Vec3 position,Level level) {
        if(level.isClientSide()) return;
        CompoundTag holder=markHolder(caster);
        CompoundTag mark=new CompoundTag();
        mark.putDouble(X,position.x());
        mark.putDouble(Y,position.y());
        mark.putDouble(Z,position.z());
        mark.putString(DIM,level.dimension().location().toString());
        holder.put(MARK,mark);
        updateHolder(caster,holder);
    }
    public static void clearMark(LivingEntity caster) {
        if(caster.level().isClientSide()) return;
        CompoundTag holder=markHolder(caster);
        holder.remove(MARK);
        updateHolder(caster,holder);
    }
    private static void message(LivingEntity caster,String key) {
        if(caster instanceof Player player && !player.level().isClientSide())
            player.sendSystemMessage(Component.translatable(ArsMagicaAPI.MOD_ID + "." + key));
    }
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity directEntity,
                                  Level level,List<ISpellModifier> modifiers,BlockHitResult target,
                                  int index,int ticksUsed) {
        if(!level.isClientSide()) {
            setMark(caster,target.getLocation(),level);
            message(caster,"mark_set");
        }
        return SpellCastResult.SUCCESS;
    }
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity directEntity,
                                  Level level,List<ISpellModifier> modifiers,EntityHitResult target,
                                  int index,int ticksUsed) {
        if(!(target.getEntity() instanceof LivingEntity)) return SpellCastResult.EFFECT_FAILED;
        if(!level.isClientSide()) {
            if(getMark(caster)!=null) {
                clearMark(caster);
                message(caster,"mark_cleared");
            } else {
                setMark(caster,target.getEntity().position(),level);
                message(caster,"mark_set");
            }
        }
        return SpellCastResult.SUCCESS;
    }
}
""",encoding="utf-8")
registry=src/"common/init/AMSpellParts.java"
once(registry,
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.ManaBlast;",
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.ManaBlast;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalMark;")
# Existing v0.36 restoration registers the historical Mark. Patch its provider
# in-place so there is only one Java constant and one Forge registry id.
import re
reg_text=registry.read_text(encoding="utf-8")
existing=re.findall(
    r'(?m)^[^\n]*RegistryObject<[^>]+>\s+MARK\s*=\s*SPELL_PARTS\.register\("mark"[^\n;]*;',
    reg_text
)
fresh='    RegistryObject<EclipseOriginalMark> MARK = SPELL_PARTS.register("mark", EclipseOriginalMark::new);'
if len(existing)==1:
    registry.write_text(reg_text.replace(existing[0],fresh,1),encoding="utf-8")
    print("PASS reused already-registered original Mark rather than duplicating it")
elif len(existing)==0:
    recall_line='    RegistryObject<Recall>             RECALL              = SPELL_PARTS.register("recall",              Recall::new);'
    if reg_text.count(recall_line)!=1:raise RuntimeError("v0.73 recall registry anchor drift")
    registry.write_text(reg_text.replace(recall_line,recall_line+"\n"+fresh,1),encoding="utf-8")
else:
    raise RuntimeError("Multiple Mark registry fields existed before v0.73")

recall=src/"common/spell/component/Recall.java"
# The original v0.43 safety patch already has the restrictive SAME DIMENSION and
# collision checks. Never replace it with an unconditional Entity.moveTo.
# This guarded injection is before the old saved-spell fallback, and explicitly
# requires the target to be living as in original 1.10.2.
once(recall,
"""        ItemStack stack = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);
        if (stack.isEmpty() || !stack.hasTag()) return SpellCastResult.EFFECT_FAILED;
        return performRecall(victim, level, stack.getTag())
                ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;""",
"""        if (!(victim instanceof LivingEntity)) return SpellCastResult.EFFECT_FAILED;
        // AM2 1.10.2: Recall is bound to the shared Mark on the CASTER, not
        // to a position captured in this particular spell item.
        CompoundTag mark = EclipseOriginalMark.getMark(caster);
        if (mark != null) {
            return performRecall(victim, level, mark)
                    ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;
        }
        // Existing restored spell NBT is preserved for already-created worlds.
        ItemStack stack = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);
        if (stack.isEmpty() || !stack.hasTag()) return SpellCastResult.EFFECT_FAILED;
        return performRecall(victim, level, stack.getTag())
                ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;""")

# Original Mark stores precise double coordinates. Retain compatibility
# with the old 1.20.1 per-spell Recall integer block positions.
once(recall,
"""                || !data.contains(X, Tag.TAG_INT)
                || !data.contains(Y, Tag.TAG_INT)
                || !data.contains(Z, Tag.TAG_INT))""",
"""                || !data.contains(X,99)
                || !data.contains(Y,99)
                || !data.contains(Z,99))""")
once(recall,
"""        double x = destination.getX() + 0.5d;
        double y = destination.getY();
        double z = destination.getZ() + 0.5d;
        if (entity instanceof ServerPlayer player)""",
"""        double x = data.contains(X,Tag.TAG_DOUBLE) ? data.getDouble(X) : destination.getX()+0.5d;
        double y = data.contains(Y,Tag.TAG_DOUBLE) ? data.getDouble(Y) : destination.getY();
        double z = data.contains(Z,Tag.TAG_DOUBLE) ? data.getDouble(Z) : destination.getZ()+0.5d;
        if(!Double.isFinite(x) || !Double.isFinite(y) || !Double.isFinite(z)
                || !level.noCollision(entity,entity.getBoundingBox().move(
                        x-entity.getX(),y-entity.getY(),z-entity.getZ())))
            return false;
        if (entity instanceof ServerPlayer player)""")

part=asset/"data/arsmagicalegacy/spell_parts/mark.json"
if part.exists(): print("CP2 source layer already has mark.json; restoring exact original Mana/recipe")
part.write_text(json.dumps({"affinities":{},"manaCost":5.0,"reagents":[],
    "recipe":[
        {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"arsmagicalegacy:red_rune"}},
        {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"minecraft:map"}}
    ]},indent=2)+"\n",encoding="utf-8")
skill=asset/"data/arsmagicalegacy/arsmagicalegacy/skill/mark.json"
skill.parent.mkdir(parents=True,exist_ok=True)
if skill.exists(): print("CP2 source layer already has mark Oculus skill; aligning coordinates")
skill.write_text(json.dumps({"cost":{"arsmagicalegacy:green":1},"hidden":False,
    "occulus_tab":"arsmagicalegacy:utility",
    "parents":["arsmagicalegacy:transplace"],"x":105,"y":345},indent=2)+"\n",encoding="utf-8")
# Original ability icon recreated as a small original red bookmark glyph, not
# copied from an external mod pack. Grayscale border fits existing Oculus UI.
png=asset/"assets/arsmagicalegacy/textures/skill/mark.png"
png.parent.mkdir(parents=True,exist_ok=True)
if png.exists(): print("CP2 source layer already contains Mark artwork; preserving existing icon")
width=16;height=16
rows=[]
for y in range(height):
    row=bytearray([0])
    for x in range(width):
        dist=abs(x-7)+abs(y-6)
        outline=(dist in (5,6) and y<11) or (5<=x<=9 and 8<=y<=13)
        fill=(dist<=4 and y<10) or (6<=x<=8 and 9<=y<=12)
        rgba=(189,54,62,255) if fill else ((47,31,44,255) if outline else (0,0,0,0))
        row.extend(rgba)
    rows.append(bytes(row))
def chunk(kind,data):
    return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
if not png.exists(): png.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,6,0,0,0))
    +chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b""))
lang=asset/"assets/arsmagicalegacy/lang/en_us.json"
data=json.loads(lang.read_text(encoding="utf-8"))
for key,value in {
    "skill.arsmagicalegacy.mark.name":"Mark",
    "skill.arsmagicalegacy.mark.description":"Bind a location and use Recall to return.",
    "arsmagicalegacy.mark_set":"Mark set",
    "arsmagicalegacy.mark_cleared":"Mark cleared"
}.items():
    if key in data: continue # retain already-restored original label
    data[key]=value
lang.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
german=asset/"assets/arsmagicalegacy/lang/de_de.json"
if german.exists():
    d=json.loads(german.read_text(encoding="utf-8"))
    d.update({"skill.arsmagicalegacy.mark.name":"Markierung",
              "skill.arsmagicalegacy.mark.description":"Setze eine Markierung und kehre mit Recall zu ihr zurück.",
              "arsmagicalegacy.mark_set":"Markierung gesetzt",
              "arsmagicalegacy.mark_cleared":"Markierung entfernt"})
    german.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
else:
    german.parent.mkdir(parents=True,exist_ok=True)
    german.write_text(json.dumps({
        "skill.arsmagicalegacy.mark.name":"Markierung",
        "skill.arsmagicalegacy.mark.description":"Setze eine Markierung und kehre mit Recall zu ihr zurück.",
        "arsmagicalegacy.mark_set":"Markierung gesetzt",
        "arsmagicalegacy.mark_cleared":"Markierung entfernt"
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
book=asset/"assets/arsmagicalegacy/patchouli_books/arcane_compendium/en_us/entries/components/mark.json"
if book.exists(): print("Preserving existing Mark Arcane Compendium entry")
if not book.exists(): book.write_text(json.dumps({"category":"arsmagicalegacy:components",
    "icon":"arsmagicalegacy:textures/skill/mark.png",
    "name":"skill.arsmagicalegacy.mark.name",
    "pages":[{"type":"patchouli:text","text":"$(bold)Original Mark$(): Place a mark on a block, then use Recall on a living creature to send it to your saved position. Target a living creature with Mark again to toggle the existing mark. Mark is stored on the caster, not on one spell item."}]},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
ver=props.read_text(encoding="utf-8")
assert ver.count("mod_version=1.5.0-restored.72")==1
props.write_text(ver.replace("mod_version=1.5.0-restored.72","mod_version=1.5.0-restored.73"),encoding="utf-8")
print("PASS v0.73 CP2: original 5-mana Mark, red rune/map crafting, Oculus skill, client icon, caster persistence + Recall")
,reg_text,re.M)
if len(existing)==1:
    line=existing[0]
    reg_text=reg_text.replace(line,
        '    RegistryObject<EclipseOriginalMark> MARK = SPELL_PARTS.register("mark", EclipseOriginalMark::new);',1)
    registry.write_text(reg_text,encoding="utf-8")
    print("PASS reused original v0.36 Mark registry instead of duplicate")
elif len(existing)==0:
    once(registry,
    "    RegistryObject<Recall>             RECALL              = SPELL_PARTS.register(\\"recall\\",              Recall::new);",
    "    RegistryObject<Recall>             RECALL              = SPELL_PARTS.register(\\"recall\\",              Recall::new);\\n"
    "    RegistryObject<EclipseOriginalMark> MARK                = SPELL_PARTS.register(\\"mark\\",                EclipseOriginalMark::new);")
else: raise RuntimeError("Multiple legacy Mark providers in source before v0.73")

recall=src/"common/spell/component/Recall.java"
# The original v0.43 safety patch already has the restrictive SAME DIMENSION and
# collision checks. Never replace it with an unconditional Entity.moveTo.
# This guarded injection is before the old saved-spell fallback, and explicitly
# requires the target to be living as in original 1.10.2.
once(recall,
"""        ItemStack stack = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);
        if (stack.isEmpty() || !stack.hasTag()) return SpellCastResult.EFFECT_FAILED;
        return performRecall(victim, level, stack.getTag())
                ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;""",
"""        if (!(victim instanceof LivingEntity)) return SpellCastResult.EFFECT_FAILED;
        // AM2 1.10.2: Recall is bound to the shared Mark on the CASTER, not
        // to a position captured in this particular spell item.
        CompoundTag mark = EclipseOriginalMark.getMark(caster);
        if (mark != null) {
            return performRecall(victim, level, mark)
                    ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;
        }
        // Existing restored spell NBT is preserved for already-created worlds.
        ItemStack stack = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);
        if (stack.isEmpty() || !stack.hasTag()) return SpellCastResult.EFFECT_FAILED;
        return performRecall(victim, level, stack.getTag())
                ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;""")

# Original Mark stores precise double coordinates. Retain compatibility
# with the old 1.20.1 per-spell Recall integer block positions.
once(recall,
"""                || !data.contains(X, Tag.TAG_INT)
                || !data.contains(Y, Tag.TAG_INT)
                || !data.contains(Z, Tag.TAG_INT))""",
"""                || !data.contains(X,99)
                || !data.contains(Y,99)
                || !data.contains(Z,99))""")
once(recall,
"""        double x = destination.getX() + 0.5d;
        double y = destination.getY();
        double z = destination.getZ() + 0.5d;
        if (entity instanceof ServerPlayer player)""",
"""        double x = data.contains(X,Tag.TAG_DOUBLE) ? data.getDouble(X) : destination.getX()+0.5d;
        double y = data.contains(Y,Tag.TAG_DOUBLE) ? data.getDouble(Y) : destination.getY();
        double z = data.contains(Z,Tag.TAG_DOUBLE) ? data.getDouble(Z) : destination.getZ()+0.5d;
        if(!Double.isFinite(x) || !Double.isFinite(y) || !Double.isFinite(z)
                || !level.noCollision(entity,entity.getBoundingBox().move(
                        x-entity.getX(),y-entity.getY(),z-entity.getZ())))
            return false;
        if (entity instanceof ServerPlayer player)""")

part=asset/"data/arsmagicalegacy/spell_parts/mark.json"
if part.exists(): print("CP2 source layer already has mark.json; restoring exact original Mana/recipe")
part.write_text(json.dumps({"affinities":{},"manaCost":5.0,"reagents":[],
    "recipe":[
        {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"arsmagicalegacy:red_rune"}},
        {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"minecraft:map"}}
    ]},indent=2)+"\n",encoding="utf-8")
skill=asset/"data/arsmagicalegacy/arsmagicalegacy/skill/mark.json"
skill.parent.mkdir(parents=True,exist_ok=True)
if skill.exists(): print("CP2 source layer already has mark Oculus skill; aligning coordinates")
skill.write_text(json.dumps({"cost":{"arsmagicalegacy:green":1},"hidden":False,
    "occulus_tab":"arsmagicalegacy:utility",
    "parents":["arsmagicalegacy:transplace"],"x":105,"y":345},indent=2)+"\n",encoding="utf-8")
# Original ability icon recreated as a small original red bookmark glyph, not
# copied from an external mod pack. Grayscale border fits existing Oculus UI.
png=asset/"assets/arsmagicalegacy/textures/skill/mark.png"
png.parent.mkdir(parents=True,exist_ok=True)
if png.exists(): print("CP2 source layer already contains Mark artwork; preserving existing icon")
width=16;height=16
rows=[]
for y in range(height):
    row=bytearray([0])
    for x in range(width):
        dist=abs(x-7)+abs(y-6)
        outline=(dist in (5,6) and y<11) or (5<=x<=9 and 8<=y<=13)
        fill=(dist<=4 and y<10) or (6<=x<=8 and 9<=y<=12)
        rgba=(189,54,62,255) if fill else ((47,31,44,255) if outline else (0,0,0,0))
        row.extend(rgba)
    rows.append(bytes(row))
def chunk(kind,data):
    return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
if not png.exists(): png.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,6,0,0,0))
    +chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b""))
lang=asset/"assets/arsmagicalegacy/lang/en_us.json"
data=json.loads(lang.read_text(encoding="utf-8"))
for key,value in {
    "skill.arsmagicalegacy.mark.name":"Mark",
    "skill.arsmagicalegacy.mark.description":"Bind a location and use Recall to return.",
    "arsmagicalegacy.mark_set":"Mark set",
    "arsmagicalegacy.mark_cleared":"Mark cleared"
}.items():
    if key in data: continue # retain already-restored original label
    data[key]=value
lang.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
german=asset/"assets/arsmagicalegacy/lang/de_de.json"
if german.exists():
    d=json.loads(german.read_text(encoding="utf-8"))
    d.update({"skill.arsmagicalegacy.mark.name":"Markierung",
              "skill.arsmagicalegacy.mark.description":"Setze eine Markierung und kehre mit Recall zu ihr zurück.",
              "arsmagicalegacy.mark_set":"Markierung gesetzt",
              "arsmagicalegacy.mark_cleared":"Markierung entfernt"})
    german.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
else:
    german.parent.mkdir(parents=True,exist_ok=True)
    german.write_text(json.dumps({
        "skill.arsmagicalegacy.mark.name":"Markierung",
        "skill.arsmagicalegacy.mark.description":"Setze eine Markierung und kehre mit Recall zu ihr zurück.",
        "arsmagicalegacy.mark_set":"Markierung gesetzt",
        "arsmagicalegacy.mark_cleared":"Markierung entfernt"
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
book=asset/"assets/arsmagicalegacy/patchouli_books/arcane_compendium/en_us/entries/components/mark.json"
if book.exists(): print("Preserving existing Mark Arcane Compendium entry")
if not book.exists(): book.write_text(json.dumps({"category":"arsmagicalegacy:components",
    "icon":"arsmagicalegacy:textures/skill/mark.png",
    "name":"skill.arsmagicalegacy.mark.name",
    "pages":[{"type":"patchouli:text","text":"$(bold)Original Mark$(): Place a mark on a block, then use Recall on a living creature to send it to your saved position. Target a living creature with Mark again to toggle the existing mark. Mark is stored on the caster, not on one spell item."}]},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
ver=props.read_text(encoding="utf-8")
assert ver.count("mod_version=1.5.0-restored.72")==1
props.write_text(ver.replace("mod_version=1.5.0-restored.72","mod_version=1.5.0-restored.73"),encoding="utf-8")
print("PASS v0.73 CP2: original 5-mana Mark, red rune/map crafting, Oculus skill, client icon, caster persistence + Recall")
