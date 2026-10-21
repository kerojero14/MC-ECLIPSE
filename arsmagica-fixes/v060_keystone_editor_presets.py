#!/usr/bin/env python3
"""v0.60: original AM2 three-rune Keystone editor and named combination presets.

Port the GuiKeystone/ItemKeystone gameplay loop using a real Forge Menu,
client Screen and server-validated network packet. Keep existing
arsmagicalegacy:keystone_runes format and all portal/lock keys unchanged.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v060_keystone_editor_presets.py arsmagica-upstream")
root=Path(sys.argv[1]); base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(rel, old, new):
    p=base/rel
    data=p.read_text(encoding="utf-8")
    if data.count(old)!=1:raise RuntimeError(f"v0.60 anchor mismatch {rel}: {old[:100]!r}, count={data.count(old)}")
    p.write_text(data.replace(old,new,1),encoding="utf-8")
def add(rel, content):
    p=base/rel
    if p.exists():raise RuntimeError("v0.60 duplicate "+rel)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding="utf-8")

# Preserve old three-rune NBT key used by the Keystone locks and teleport route.
item="common/item/EclipseKeystoneItem.java"
edit(item, "import net.minecraft.network.chat.Component;",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneMenu;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraftforge.network.NetworkHooks;
import java.util.ArrayList;
import java.util.List;""")
edit(item, "    public EclipseKeystoneItem() {super(new Item.Properties().stacksTo(1));}",
"""    // Original AM2 ItemKeystone NBT names for stored presets and their order.
    public static final String PRESET_COUNT="numKeystoneCombinations";
    public static final int MAX_PRESETS=16;
    public static final int MAX_NAME_LENGTH=24;
    public record KeystoneCombination(String name,int[] colors) {}

    public EclipseKeystoneItem() {super(new Item.Properties().stacksTo(1));}

    public static boolean validColors(int[] colors) {
        if(colors==null || colors.length!=3)return false;
        for(int color:colors)if(color<0 || color>15)return false;
        return true;
    }
    public static int[] getColors(ItemStack stack) {
        if(!stack.hasTag() || !stack.getTag().contains(KEY,11))
            return new int[]{-1,-1,-1};
        int[] colors=stack.getTag().getIntArray(KEY);
        return validColors(colors) ? colors : new int[]{-1,-1,-1};
    }
    public static boolean hasRunes(Player player,int[] colors) {
        if(!validColors(colors))return false;
        int[] needed=new int[16];
        for(int color:colors)needed[color]++;
        for(int slot=0;slot<player.getInventory().getContainerSize();slot++) {
            ItemStack stack=player.getInventory().getItem(slot);
            if(stack.getItem() instanceof ColoredRuneItem rune)
                needed[rune.getDyeColor().getId()]-=stack.getCount();
        }
        for(int value:needed)if(value>0)return false;
        return true;
    }
    public static boolean program(ItemStack stack,Player player,int[] colors) {
        if(!(stack.getItem() instanceof EclipseKeystoneItem) ||
                !hasRunes(player,colors))return false;
        stack.getOrCreateTag().putIntArray(KEY,colors.clone());
        return true;
    }
    public static int numCombinations(ItemStack stack) {
        if(!stack.hasTag())return 0;
        return Math.max(0,Math.min(MAX_PRESETS,stack.getTag().getInt(PRESET_COUNT)));
    }
    public static KeystoneCombination getCombination(ItemStack stack,int index) {
        if(index<0 || index>=numCombinations(stack))return null;
        var tag=stack.getTag();
        String name=tag.getString("Combination_"+index+"_name");
        int[] runes=tag.getIntArray("Combination_"+index+"_metas");
        if(name.isBlank() || name.length()>MAX_NAME_LENGTH || !validColors(runes))return null;
        return new KeystoneCombination(name,runes);
    }
    public static List<KeystoneCombination> combinations(ItemStack stack) {
        List<KeystoneCombination> result=new ArrayList<>();
        for(int i=0;i<numCombinations(stack);i++) {
            KeystoneCombination combo=getCombination(stack,i);
            if(combo!=null)result.add(combo);
        }
        return result;
    }
    public static boolean saveCombination(ItemStack stack,String name,int[] colors) {
        if(!(stack.getItem() instanceof EclipseKeystoneItem) ||
                name==null || !validColors(colors))return false;
        String cleaned=name.strip();
        if(cleaned.isEmpty() || cleaned.length()>MAX_NAME_LENGTH)return false;
        int count=numCombinations(stack), target=-1;
        for(int i=0;i<count;i++) {
            KeystoneCombination existing=getCombination(stack,i);
            if(existing!=null && existing.name().equalsIgnoreCase(cleaned)) {
                target=i;break;
            }
        }
        if(target<0) {
            if(count>=MAX_PRESETS)return false;
            target=count;
        }
        var data=stack.getOrCreateTag();
        data.putString("Combination_"+target+"_name",cleaned);
        data.putIntArray("Combination_"+target+"_metas",colors.clone());
        if(target==count)data.putInt(PRESET_COUNT,count+1);
        return true;
    }
    public static boolean deleteCombination(ItemStack stack,int index) {
        int count=numCombinations(stack);
        if(index<0 || index>=count)return false;
        var data=stack.getOrCreateTag();
        for(int i=index;i<count-1;i++) {
            data.putString("Combination_"+i+"_name",
                    data.getString("Combination_"+(i+1)+"_name"));
            data.putIntArray("Combination_"+i+"_metas",
                    data.getIntArray("Combination_"+(i+1)+"_metas"));
        }
        data.remove("Combination_"+(count-1)+"_name");
        data.remove("Combination_"+(count-1)+"_metas");
        data.putInt(PRESET_COUNT,count-1);
        return true;
    }""")
start='    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player,'
if start not in (base/item).read_text():raise RuntimeError("Keystone use marker missing")
a=(base/item).read_text();at=a.index(start);e=a.rfind("\n}")
if e<=at:raise RuntimeError("Keystone item class close missing")
a=a[:at]+"""    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player,
                                                               InteractionHand hand) {
        ItemStack stack=player.getItemInHand(hand);
        if(!player.isShiftKeyDown())return InteractionResultHolder.pass(stack);
        if(!level.isClientSide() && player instanceof ServerPlayer server) {
            NetworkHooks.openScreen(server,
                    new SimpleMenuProvider((id,inv,p) ->
                            new EclipseKeystoneMenu(id,inv,hand),
                            Component.literal("Keystone Rune Editor")),
                    buffer -> buffer.writeEnum(hand));
        }
        return InteractionResultHolder.sidedSuccess(stack,level.isClientSide());
    }
""" +a[e:]
(base/item).write_text(a,encoding="utf-8")

add("common/menu/EclipseKeystoneMenu.java","""package com.github.minecraftschurlimods.arsmagicalegacy.common.menu;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** Server-backed Keystone editor. The held Keystone is bound to this menu.
 * Its hotbar (or offhand) slot remains synced but cannot be extracted through
 * the GUI. Every state-changing packet checks the open menu and held item.
 */
public final class EclipseKeystoneMenu extends AbstractContainerMenu {
    private final Inventory inventory;
    private final InteractionHand hand;

    public EclipseKeystoneMenu(int id,Inventory inventory,InteractionHand hand) {
        super(AMMenuTypes.KEYSTONE_EDITOR.get(),id);
        this.inventory=inventory;
        this.hand=hand;
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(inventory,9+row*9+col,36+col*18,135+row*18));
        for(int col=0;col<9;col++) {
            final int index=col;
            addSlot(new Slot(inventory,index,36+col*18,193) {
                @Override public boolean mayPickup(Player player) {
                    return !(hand==InteractionHand.MAIN_HAND && index==inventory.selected);
                }
                @Override public boolean mayPlace(ItemStack stack) {
                    return !(hand==InteractionHand.MAIN_HAND && index==inventory.selected);
                }
            });
        }
        // The offhand Keystone also needs a tracked slot for NBT client sync.
        // It lives outside the visual panel and is never interactable.
        addSlot(new Slot(inventory,40,-1000,-1000) {
            @Override public boolean mayPickup(Player player){return false;}
            @Override public boolean mayPlace(ItemStack stack){return false;}
        });
    }
    public EclipseKeystoneMenu(int id,Inventory inventory,FriendlyByteBuf data) {
        this(id,inventory,data.readEnum(InteractionHand.class));
    }
    public InteractionHand hand(){return hand;}
    public ItemStack keystone(){return inventory.player.getItemInHand(hand);}
    @Override public boolean stillValid(Player player) {
        return player==inventory.player && keystone().getItem() instanceof EclipseKeystoneItem;
    }
    @Override public ItemStack quickMoveStack(Player player,int index) {
        // No rune copying/shift-transfer into ghost rune slots.
        return ItemStack.EMPTY;
    }
}
""")
add("network/EclipseKeystoneEditPacket.java","""package com.github.minecraftschurlimods.arsmagicalegacy.network;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneMenu;
import com.github.minecraftschurlimods.simplenetlib.IPacket;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.network.NetworkEvent;

/** Commands operate on the held Keystone in the active menu, never on a
 * client-supplied ItemStack, inventory slot ID, or arbitrary BlockPos.
 */
public record EclipseKeystoneEditPacket(int action,int[] colors,int preset,String name) implements IPacket {
    public static final ResourceLocation ID=new ResourceLocation(ArsMagicaAPI.MOD_ID,"keystone_editor");
    public static final int PROGRAM=0, SAVE=1, RECALL=2, DELETE=3;

    public EclipseKeystoneEditPacket(FriendlyByteBuf buf) {
        this(buf.readVarInt(),
             new int[]{buf.readVarInt(),buf.readVarInt(),buf.readVarInt()},
             buf.readVarInt(),buf.readUtf(EclipseKeystoneItem.MAX_NAME_LENGTH));
    }
    @Override public ResourceLocation id(){return ID;}
    @Override public void serialize(FriendlyByteBuf buf) {
        buf.writeVarInt(action);
        for(int i=0;i<3;i++)buf.writeVarInt(colors[i]);
        buf.writeVarInt(preset);
        buf.writeUtf(name,EclipseKeystoneItem.MAX_NAME_LENGTH);
    }
    @Override public void handle(NetworkEvent.Context context) {
        context.enqueueWork(() -> {
            ServerPlayer player=context.getSender();
            if(player==null || !(player.containerMenu instanceof EclipseKeystoneMenu menu)
                    || !menu.stillValid(player))return;
            ItemStack stack=menu.keystone();
            boolean ok=false;
            if(action==PROGRAM) {
                ok=EclipseKeystoneItem.program(stack,player,colors);
            } else if(action==SAVE) {
                if(EclipseKeystoneItem.hasRunes(player,colors) &&
                        EclipseKeystoneItem.saveCombination(stack,name,colors)) {
                    ok=EclipseKeystoneItem.program(stack,player,colors);
                }
            } else if(action==RECALL) {
                var combo=EclipseKeystoneItem.getCombination(stack,preset);
                ok=combo!=null && EclipseKeystoneItem.program(stack,player,combo.colors());
            } else if(action==DELETE) {
                ok=EclipseKeystoneItem.deleteCombination(stack,preset);
            }
            if(!ok) {
                player.displayClientMessage(Component.literal(
                    "Keystone: missing runes, invalid combination, or no matching preset"),true);
            }
            menu.broadcastChanges();
            player.inventoryMenu.broadcastChanges();
        });
    }
}
""")
edit("common/init/AMMenuTypes.java",
'    RegistryObject<MenuType<SpellBookMenu>>        SPELL_BOOK',
'    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneMenu>> KEYSTONE_EDITOR = AMRegistries.MENU_TYPES.register("keystone_editor", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneMenu::new));\n    RegistryObject<MenuType<SpellBookMenu>>        SPELL_BOOK')
edit("ArsMagicaLegacy.java",
'        NETWORK_HANDLER.register(SpellBookNextSpellPacket.ID, SpellBookNextSpellPacket.class, NetworkDirection.PLAY_TO_SERVER);',
'        NETWORK_HANDLER.register(SpellBookNextSpellPacket.ID, SpellBookNextSpellPacket.class, NetworkDirection.PLAY_TO_SERVER);\n'
'        NETWORK_HANDLER.register(com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.ID, com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.class, NetworkDirection.PLAY_TO_SERVER);')
props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.59")!=1:raise RuntimeError("v0.60 requires v0.59 base")
props.write_text(t.replace("mod_version=1.5.0-restored.59","mod_version=1.5.0-restored.60"),encoding="utf-8")
print("PASS v0.60 Keystone item NBT original named presets, menu, C2S inventory-validated packets")
