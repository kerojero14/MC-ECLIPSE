#!/usr/bin/env python3
"""CP8 v1.66: migrate staff NBT keys to historical AM2 names without
breaking already authored CP8 v1.53-v1.65 saves.
Original ItemSpellStaff fields: current_charge, spell_to_cast, spell_name.
Missing NBT still yields zero charge, never free refill.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v166_cp8_staff_historical_nbt_migration.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/item/EclipseSpellStaffItem.java"
s=p.read_text(encoding="utf-8")
def patch(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("CP8 v1.66 staff NBT anchor drift "+repr(old[:90]))
 s=s.replace(old,new,1)
patch("""    private static final String SPELL_KEY="cp8_staff_spell";
    private static final String CHARGE_KEY="cp8_staff_charge";
    private static final String NAME_KEY="cp8_staff_spell_name";""",
"""    // Original AM2 ItemSpellStaff serialization field names.
    private static final String SPELL_KEY="spell_to_cast";
    private static final String CHARGE_KEY="current_charge";
    private static final String NAME_KEY="spell_name";
    // Preserve existing CP8 v1.53-v1.65 saved item NBT as input aliases.
    private static final String OLD_SPELL="cp8_staff_spell";
    private static final String OLD_CHARGE="cp8_staff_charge";
    private static final String OLD_NAME="cp8_staff_spell_name";""")
patch("""        if(!staff.hasTag() || !staff.getTag().contains(SPELL_KEY,Tag.TAG_COMPOUND))
            return ItemStack.EMPTY;
        try {
            ItemStack spell=ItemStack.of(staff.getTag().getCompound(SPELL_KEY));""",
"""        if(!staff.hasTag())return ItemStack.EMPTY;
        CompoundTag tag=staff.getTag();
        String key=tag.contains(SPELL_KEY,Tag.TAG_COMPOUND)?SPELL_KEY:OLD_SPELL;
        if(!tag.contains(key,Tag.TAG_COMPOUND))return ItemStack.EMPTY;
        try {
            ItemStack spell=ItemStack.of(tag.getCompound(key));""")
patch("""        if(!nbt.contains(CHARGE_KEY,Tag.TAG_FLOAT))return 0;
        float value=nbt.getFloat(CHARGE_KEY);""",
"""        String key=nbt.contains(CHARGE_KEY,Tag.TAG_FLOAT)?CHARGE_KEY:OLD_CHARGE;
        if(!nbt.contains(key,Tag.TAG_FLOAT))return 0;
        float value=nbt.getFloat(key);""")
patch("""        if(stack.hasTag() && stack.getTag().contains(NAME_KEY,Tag.TAG_STRING))
            lines.add(Component.literal("Spell: "+stack.getTag().getString(NAME_KEY)));""",
"""        if(stack.hasTag()){
            var tag=stack.getTag();
            String key=tag.contains(NAME_KEY,Tag.TAG_STRING)?NAME_KEY:OLD_NAME;
            if(tag.contains(key,Tag.TAG_STRING))
                lines.add(Component.literal("Spell: "+tag.getString(key)));
        }""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.165")!=1:raise RuntimeError("CP8 v1.66 must follow v1.65")
props.write_text(s.replace("mod_version=1.5.0-restored.165",
                           "mod_version=1.5.0-restored.166"),encoding="utf-8")
print("CP8 v1.66 historic staff NBT keys and backwards-compatible CP8 aliases staged, no build")
