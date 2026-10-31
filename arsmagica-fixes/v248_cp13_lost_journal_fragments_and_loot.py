#!/usr/bin/env python3
"""CP13 v2.48 – real collectible Lost Journal fragments with the
original user 1.10.2 ItemLostJournal NBT contract:
"title" and "story_part", one item per fragment, random chest loot.

The JAR contains ItemLostJournal / StoryManager and its format but NOT
the original story text resources. As a deliberate placeholder, four
freshly written in-universe field note fragments can be opened in the
actual 1.20.1 BookViewScreen. Do NOT claim original story prose parity.

Existing Forge AddPoolToTable loot modifiers are REUSED; new pools
are appended to select already-modified chests. No duplicate loot
modifier registration and no automatic distribution into old worlds.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v248_cp13_lost_journal_fragments_and_loot.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def write(rel,source):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP13 Lost Journal source file collision: "+rel)
 p.write_text(source,encoding="utf-8")
def patch(rel,a,b):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(a)!=1:raise RuntimeError("CP13 Lost Journal registry anchor drift "+rel+" "+repr(a[:80]))
 p.write_text(s.replace(a,b,1),encoding="utf-8")

write("common/item/EclipseLostJournalItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original Lost Journal NBT keeps story title and part on the ITEM,
 * not player capability. The actual original resource texts were not
 * included in the supplied JAR; functional reader uses separate
 * freshly written lore until authentic text resources are provided.
 */
public final class EclipseLostJournalItem extends Item {
    public static final int VOLUMES=4;
    public EclipseLostJournalItem(){super(new Properties().stacksTo(1));}
    public static int volume(ItemStack stack){
        var tag=stack.getTag();
        return tag==null?0:Math.max(0,Math.min(VOLUMES-1,tag.getInt("story_part")));
    }
    public static ItemStack fragment(EclipseLostJournalItem item,int part){
        ItemStack book=new ItemStack(item);
        book.getOrCreateTag().putString("title","Recovered Arcane Field Notes");
        book.getOrCreateTag().putInt("story_part",
            Math.max(0,Math.min(VOLUMES-1,part)));
        return book;
    }
    @Override public Component getName(ItemStack stack){
        return Component.translatable("item.arsmagicalegacy.lost_journal")
            .copy().append(Component.literal(" – Vol. "+(volume(stack)+1)));
    }
    @Override public InteractionResultHolder<ItemStack> use(Level level,
              Player player,InteractionHand hand){
        ItemStack book=player.getItemInHand(hand);
        if(level.isClientSide){
            // Client-only class is not loaded on a Dedicated Server.
            DistExecutor.unsafeRunWhenOn(Dist.CLIENT,
                ()->()->com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseLostJournalReader.open(book));
            return InteractionResultHolder.success(book);
        }
        return InteractionResultHolder.consume(book);
    }
    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,
             List<Component> text,TooltipFlag flag){
        super.appendHoverText(stack,level,text,flag);
        text.add(Component.translatable(
            "tooltip.arsmagicalegacy.lost_journal.volume",volume(stack)+1));
    }
}
""")
write("client/gui/EclipseLostJournalReader.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLostJournalItem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.BookViewScreen;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** A genuine vanilla 1.20.1 BookViewScreen with original-style
 * readable fragments. TEXT is newly written placeholder content,
 * not claimed as the missing original 1.10.2 Story files.
 */
public final class EclipseLostJournalReader {
    private static final String[][] PAGES={
        {"Recovered Arcane Field Notes – I\n\nThe first signs of magic are easy to mistake for ordinary stones. Vinteum veins lie below the surface, while Chimerite and Topaz wait for patient explorers.",
         "I walked beneath a canopy of Witchwood. The smaller trees grow from single saplings; the giants rise when four are planted together. A few strange flowers marked the path."},
        {"Recovered Arcane Field Notes – II\n\nMoonstone does not behave like other minerals. On certain nights, rare meteors descend near experienced mages, leaving altered stone and traces of liquid essence.",
         "The obelisks and conduits demand measured power. A wizard who borrows Etherium without accounting for its cost will soon find an empty altar."},
        {"Recovered Arcane Field Notes – III\n\nFlicker Habitats can move more than one may expect. A crystal marker can select a route, regulate quantities, or send the materials required by a crafting altar.",
         "Runes are not mere decoration. Their colors become a code for keystones; careful pairing protects a chamber from unwanted visitors."},
        {"Recovered Arcane Field Notes – IV\n\nAstral barriers guard against sudden teleportation while charged. The focus defines their reach. An unpowered ward is only a monument.",
         "These notes are incomplete. The Arcane Compendium contains the practical methods for spell creation, affinity and the rituals of the Guardians."}
    };
    private EclipseLostJournalReader(){}
    public static void open(ItemStack original){
        ItemStack view=new ItemStack(Items.WRITTEN_BOOK);
        var tag=view.getOrCreateTag();
        tag.putString("title","Recovered Field Notes – Volume "+
                       (EclipseLostJournalItem.volume(original)+1));
        tag.putString("author","An Unknown Mage");
        tag.putInt("generation",0);
        ListTag pages=new ListTag();
        for(String text:PAGES[EclipseLostJournalItem.volume(original)]){
            pages.add(StringTag.valueOf(
                Component.Serializer.toJson(Component.literal(text))));
        }
        tag.put("pages",pages);
        Minecraft.getInstance().setScreen(
            new BookViewScreen(new BookViewScreen.WrittenBookAccess(view)));
    }
}
""")
patch("common/init/AMItems.java",
 '    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
 '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLostJournalItem> LOST_JOURNAL =
        ITEMS.register("lost_journal", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLostJournalItem::new);
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
patch("common/init/EclipseOriginalCreativeVisibility.java",
 '            event.accept(AMItems.SEER_STONE);',
 '''            for(int part=0;part<4;part++)event.accept(
                com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLostJournalItem.fragment(
                    AMItems.LOST_JOURNAL.get(),part));
            event.accept(AMItems.SEER_STONE);''')
assets=root/"src/main/resources/assets/arsmagicalegacy"
p=assets/"models/item/lost_journal.json"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 LostJournal item model collision")
p.write_text(json.dumps({"parent":"minecraft:item/generated",
 "textures":{"layer0":"minecraft:item/written_book"}},indent=2)+"\n",encoding="utf-8")
for lang,label,hint in (
 ("en_us","Lost Journal","Volume %s – a recovered piece of arcane lore"),
 ("de_de","Verlorenes Journal","Band %s – ein wiederentdecktes Stück arkaner Überlieferung")):
 p=assets/"lang"/(lang+".json");d=json.loads(p.read_text(encoding="utf-8"))
 d["item.arsmagicalegacy.lost_journal"]=label
 d["tooltip.arsmagicalegacy.lost_journal.volume"]=hint
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

data=root/"src/main/generated/data/arsmagicalegacy/loot_tables"
pool=data/"chests/cp13_lost_journal_volumes.json"
pool.parent.mkdir(parents=True,exist_ok=True)
if pool.exists():raise RuntimeError("CP13 original lore-fragment pool collision")
pool.write_text(json.dumps({"type":"minecraft:chest","pools":[{
 "rolls":1,
 "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:lost_journal",
   "weight":1,"functions":[{"function":"minecraft:set_nbt",
      "tag":'{title:"Recovered Arcane Field Notes",story_part:'+str(part)+'}'}]}
   for part in range(4)]
}]},indent=2)+"\n",encoding="utf-8")

# Reuse upstream existing AddPoolToTableModifier: modify ONLY the attached
# per-chest source table, preserving existing Affinity Tome entries exactly.
for chest in ("stronghold_library","simple_dungeon",
              "abandoned_mineshaft","woodland_mansion"):
 file=data/"chests/modify"/(chest+".json")
 obj=json.loads(file.read_text(encoding="utf-8"))
 if obj["type"]!="minecraft:chest":raise RuntimeError("Unexpected chest table type "+chest)
 poolName={"rolls":1,"entries":[
     {"type":"minecraft:loot_table",
      "name":"arsmagicalegacy:chests/cp13_lost_journal_volumes","weight":2},
     {"type":"minecraft:empty","weight":98}
 ]}
 if poolName in obj["pools"]:raise RuntimeError("CP13 LostJournal loot pool duplicated")
 obj["pools"].append(poolName)
 file.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.247")!=1:
 raise RuntimeError("CP13 v2.48 follows v2.47")
props.write_text(v.replace("mod_version=1.5.0-restored.247",
                           "mod_version=1.5.0-restored.248"),encoding="utf-8")
print("CP13 v2.48 Lost Journal: 4 readable story_part volumes, original NBT structure, 4 existing chest loot pools reused; prose NOT original")
