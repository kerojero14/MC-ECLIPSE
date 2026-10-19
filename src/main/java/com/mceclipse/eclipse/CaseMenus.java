package com.mceclipse.eclipse;
import net.minecraft.network.chat.Component;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.extensions.IForgeMenuType;
import net.minecraftforge.registries.*;

public final class CaseMenus {
    private CaseMenus(){}
    public static final DeferredRegister<MenuType<?>> MENUS=DeferredRegister.create(ForgeRegistries.MENU_TYPES,EclipseMod.ID);
    public static final RegistryObject<MenuType<CaseMenu>> OPENING=MENUS.register("case_opening",
        ()->IForgeMenuType.create((id,inv,data)->new CaseMenu(id,inv,data.readVarInt(),data.readItem())));
}
class CaseMenu extends AbstractContainerMenu {
    final int type;
    final ItemStack reward;
    CaseMenu(int id,Inventory inventory,int type,ItemStack reward){
        super(CaseMenus.OPENING.get(),id);this.type=type;this.reward=reward.copy();
    }
    @Override public boolean stillValid(Player user){return true;}
    @Override public ItemStack quickMoveStack(Player user,int index){return ItemStack.EMPTY;}
    record Provider(int type,ItemStack reward) implements MenuProvider {
        @Override public Component getDisplayName(){return Component.literal("ECLIPSE — Mystery Case");}
        @Override public AbstractContainerMenu createMenu(int id,Inventory inv,Player player){return new CaseMenu(id,inv,type,reward);}
    }
}
