#!/usr/bin/env python3
"""CP13 v2.44: original ItemJournal XP bank with player ownership, and
original shapeless recipe ARCANE affinity essence + WRITABLE_BOOK.
Original user's 1.10.2 JAR am2.items.ItemJournal bytecode:
- first use binds player name as Owner; shift+right-click moves at most
  10 actual experience points into Stored_XP, ordinary right-click
  withdraws at most 10, with foreign-owner denial.
- AMRecipes constructor uses am2/defs/ItemDefs.essence ARCANE metadata
  and net/minecraft/init/Items.field_151099_bA = writable_book.
Modern port uses UUID for stable ownership, preserving original XP
economy and preventing name changes/rename-driven theft.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v244_cp13_original_xp_journal.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def one(rel,a,b):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(a)!=1:raise RuntimeError("CP13 Journal source drift "+rel+" "+repr(a[:80]))
 p.write_text(s.replace(a,b,1),encoding="utf-8")
p=src/"common/item/EclipseOriginalJournalItem.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 XP Journal class already registered")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import java.util.List;
import java.util.UUID;

/** Original ItemJournal XP battery: 10 raw XP points per click.
 * NBT owner UUID replaces old mutable name for multiplayer safety.
 * No free XP in creative, no cross-owner transfers, no integer overflow.
 */
public final class EclipseOriginalJournalItem extends Item {
    public static final int TRANSFER=10;
    public static final int MAX_STORED=1000000;
    private static final String OWNER="cp13OwnerUuid";
    private static final String OWNER_NAME="cp13OwnerName";
    private static final String XP="Stored_XP";
    public EclipseOriginalJournalItem(){super(new Properties().stacksTo(1));}
    public static int stored(ItemStack book){
        CompoundTag tag=book.getTag();
        return tag==null?0:Math.max(0,Math.min(MAX_STORED,tag.getInt(XP)));
    }
    @Nullable public static UUID owner(ItemStack book){
        CompoundTag tag=book.getTag();
        return tag!=null&&tag.hasUUID(OWNER)?tag.getUUID(OWNER):null;
    }
    public static boolean belongsTo(ItemStack book,Player player){
        UUID owner=owner(book);
        return owner==null||owner.equals(player.getUUID());
    }
    /** Client never mutates XP or ItemStack. Returns amount actually
     * moved, never more than a real player had or storage could hold.
     */
    public static int move(Player player,ItemStack journal,boolean deposit){
        if(player.level().isClientSide||journal.isEmpty()
            ||!(journal.getItem() instanceof EclipseOriginalJournalItem)
            ||!belongsTo(journal,player))return 0;
        CompoundTag tag=journal.getOrCreateTag();
        if(!tag.hasUUID(OWNER)){
            tag.putUUID(OWNER,player.getUUID());
            tag.putString(OWNER_NAME,player.getGameProfile().getName());
        }
        int current=stored(journal);
        if(deposit){
            int available=Math.max(0,player.totalExperience);
            int amount=Math.min(TRANSFER,Math.min(available,MAX_STORED-current));
            if(amount<=0)return 0;
            player.giveExperiencePoints(-amount);
            tag.putInt(XP,current+amount);
            return amount;
        }
        int room=Integer.MAX_VALUE-Math.max(0,player.totalExperience);
        int amount=Math.min(TRANSFER,Math.min(current,room));
        if(amount<=0)return 0;
        player.giveExperiencePoints(amount);
        tag.putInt(XP,current-amount);
        return amount;
    }
    @Override public InteractionResultHolder<ItemStack> use(Level level,Player player,
                                                             InteractionHand hand){
        ItemStack book=player.getItemInHand(hand);
        if(level.isClientSide)return InteractionResultHolder.success(book);
        if(!belongsTo(book,player)){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.journal.not_owner"),true);
            return InteractionResultHolder.fail(book);
        }
        int moved=move(player,book,player.isShiftKeyDown());
        player.displayClientMessage(Component.translatable(
            player.isShiftKeyDown()?
              "message.arsmagicalegacy.journal.deposited":
              "message.arsmagicalegacy.journal.withdrawn",moved),true);
        return InteractionResultHolder.consume(book);
    }
    @Override public boolean isFoil(ItemStack stack){return stored(stack)>0;}
    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,
                                           List<Component> lines,TooltipFlag flag){
        super.appendHoverText(stack,level,lines,flag);
        CompoundTag tag=stack.getTag();
        lines.add(Component.translatable("tooltip.arsmagicalegacy.journal.stored",
                    stored(stack)).withStyle(ChatFormatting.AQUA));
        if(tag!=null&&tag.hasUUID(OWNER))
            lines.add(Component.translatable("tooltip.arsmagicalegacy.journal.owner",
                    tag.getString(OWNER_NAME)).withStyle(ChatFormatting.GRAY));
        else lines.add(Component.translatable(
                    "tooltip.arsmagicalegacy.journal.unbound").withStyle(ChatFormatting.GRAY));
    }
}
""",encoding="utf-8")
one("common/init/AMItems.java",
    '    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
    '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseOriginalJournalItem> JOURNAL =
        ITEMS.register("journal", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseOriginalJournalItem::new);
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
one("common/init/EclipseOriginalCreativeVisibility.java",
    '            event.accept(AMItems.SEER_STONE);',
    '''            event.accept(AMItems.JOURNAL);
            event.accept(AMItems.SEER_STONE);''')
resources=root/"src/main/resources/assets/arsmagicalegacy"
path=resources/"models/item/journal.json"
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists():raise RuntimeError("CP13 XP Journal model existing")
path.write_text(json.dumps({"parent":"minecraft:item/generated","textures":{
 "layer0":"minecraft:item/writable_book"}},indent=2)+"\n",encoding="utf-8")
for key,name in (("en_us","Journal"),("de_de","Erfahrungsjournal")):
 p=resources/"lang"/(key+".json");t=json.loads(p.read_text(encoding="utf-8"))
 t.update({
 "item.arsmagicalegacy.journal":name,
 "tooltip.arsmagicalegacy.journal.stored":"Stored XP: %s" if key=="en_us" else "Gespeicherte XP: %s",
 "tooltip.arsmagicalegacy.journal.owner":"Owner: %s" if key=="en_us" else "Besitzer: %s",
 "tooltip.arsmagicalegacy.journal.unbound":"Unbound (first use binds)" if key=="en_us" else "Ungebunden (erste Nutzung bindet)",
 "message.arsmagicalegacy.journal.not_owner":"This journal belongs to another player." if key=="en_us" else "Dieses Journal gehört einem anderen Spieler.",
 "message.arsmagicalegacy.journal.deposited":"Deposited %s XP." if key=="en_us" else "%s XP eingelagert.",
 "message.arsmagicalegacy.journal.withdrawn":"Withdrew %s XP." if key=="en_us" else "%s XP entnommen."})
 p.write_text(json.dumps(t,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
recipe=root/"src/main/generated/data/arsmagicalegacy/recipes/journal.json"
recipe.parent.mkdir(parents=True,exist_ok=True)
if recipe.exists():raise RuntimeError("Original journal recipe duplicate")
recipe.write_text(json.dumps({
 "type":"minecraft:crafting_shapeless","category":"misc",
 "ingredients":[
  {"type":"forge:nbt","item":"arsmagicalegacy:affinity_essence",
   "count":1,"nbt":'{\"arsmagicalegacy:affinity\":\"arsmagicalegacy:arcane\"}'},
  {"item":"minecraft:writable_book"}],
 "result":{"item":"arsmagicalegacy:journal","count":1}
},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.243")!=1:
 raise RuntimeError("CP13 v2.44 after v2.43")
props.write_text(s.replace("mod_version=1.5.0-restored.243",
                           "mod_version=1.5.0-restored.244"),encoding="utf-8")
print("CP13 v2.44 original XP Journal: owner UUID, 10XP/click, no free XP, exact ARCANE essence + writable book recipe; source only")
