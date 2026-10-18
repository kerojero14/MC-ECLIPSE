package com.mceclipse.eclipse;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

@Mod.EventBusSubscriber(modid=EclipseMod.ID,bus=Mod.EventBusSubscriber.Bus.MOD,value=Dist.CLIENT)
public final class CaseScreen extends AbstractContainerScreen<CaseMenu>{
    private final List<ItemStack> reel=new ArrayList<>();
    private int ticks=0, lastIndex=0, lastSoundTick=-10;
    private boolean openingSoundPlayed=false;
    private static final int WIN=60, DURATION=120, WIDTH=47;

    public CaseScreen(CaseMenu menu,Inventory inv,Component title){
        super(menu,inv,title);
        imageWidth=306;imageHeight=178;inventoryLabelY=10000;titleLabelY=10000;
        RandomSource random=RandomSource.create();
        for(int i=0;i<WIN+8;i++)reel.add(i==WIN?menu.reward.copy():EclipseMod.prize(menu.type,random));
    }
    @Override protected void init() {
        super.init();
        // init can be called again on resize; never restart the roulette sound then.
        if(!openingSoundPlayed){
            openingSoundPlayed=true;
            playCue(CaseSounds.CASE_OPEN.get(),1.0f);
        }
    }
    private static void playCue(SoundEvent event,float pitch) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(event,pitch));
    }
    private double position(double t){
        double x=Math.max(0.0,Math.min(1.0,t/DURATION));
        return WIN*(1.0-Math.pow(1.0-x,3.0));
    }
    private SoundEvent winSound() {
        // The reward is selected on the server. Sound rarity depends on the actual item,
        // never on a client-side roll or only on the rarity of the case.
        Item reward=menu.reward.getItem();
        if(reward==EclipseMod.GEAR.get("eclipsium_greatsword").get()
            || reward==EclipseMod.GEAR.get("firstlight_crown").get())
            return CaseSounds.MYTHIC_REWARD.get();
        if(reward==EclipseMod.GEAR.get("kinglight_blade").get()
            || reward==EclipseMod.GEAR.get("void_reaper").get()
            || reward==EclipseMod.GEAR.get("starfall_bow").get()
            || reward==EclipseMod.GEAR.get("sunbound_helm").get())
            return CaseSounds.LEGENDARY_REWARD.get();
        return CaseSounds.REWARD.get();
    }
    @Override protected void containerTick(){
        super.containerTick();
        if(ticks>=DURATION)return;
        ++ticks;
        int index=(int)Math.floor(position(ticks));
        // Sync short audio ticks to actual card transitions, not arbitrary frames.
        // Fast phase: throttle to one tick per 2 game ticks to prevent sound spam.
        if(index>lastIndex){
            int interval=ticks<=68?2:1;
            if(ticks-lastSoundTick>=interval){
                boolean slow=ticks>=75;
                float pitch=slow?(0.84f+0.14f*(DURATION-ticks)/(DURATION-75f))
                    :(1.14f-0.20f*ticks/75f);
                playCue(slow?CaseSounds.REEL_SLOW.get():CaseSounds.REEL_TICK.get(),pitch);
                lastSoundTick=ticks;
            }
            lastIndex=index;
        }
        if(ticks==DURATION)playCue(winSound(),1.0f);
    }
    @Override protected void renderBg(GuiGraphics g,float partial,int mouseX,int mouseY){
        int l=leftPos,t=topPos,m=l+imageWidth/2;
        int c=0xFF000000|EclipseMod.COLORS[Math.max(0,Math.min(4,menu.type))];
        g.fill(l,t,l+imageWidth,t+imageHeight,0xFF10131D);
        g.fill(l+2,t+2,l+imageWidth-2,t+6,c);
        g.drawCenteredString(font,"ECLIPSE — CASE OPENING",m,t+24,0xFFF9E0B8);
        g.drawCenteredString(font,"Your reward is server-selected",m,t+42,0xFFA9AEBC);
        int y=t+69;
        g.fill(l+9,y-4,l+imageWidth-9,y+50,0xFF060B17);
        double offset=position(ticks+Math.min(1,partial));
        g.enableScissor(l+13,y-2,l+imageWidth-13,y+49);
        for(int i=Math.max(0,(int)offset-5);i<=Math.min(reel.size()-1,(int)offset+5);i++){
            int x=(int)Math.round(m+(i-offset)*WIDTH)-20;
            g.fill(x-3,y,x+42,y+42,0xFF242F44);
            g.fill(x-3,y+38,x+42,y+42,(i==WIN?0xFFEAB34F:0xFF5479AE));
            g.renderItem(reel.get(i),x+10,y+10);
        }
        g.disableScissor();
        g.fill(m-2,y-10,m+2,y+49,0xFFFFD65E);
        g.fill(l+12,t+141,l+imageWidth-12,t+146,0xFF202838);
        g.fill(l+12,t+141,l+12+(int)((imageWidth-24)*Math.min(1,ticks/(float)DURATION)),t+146,c);
        if(ticks==DURATION)g.drawCenteredString(font,menu.reward.getHoverName(),m,t+154,0xFFFFE6B5);
    }
    @Override public void render(GuiGraphics g,int mx,int my,float delta){
        renderBackground(g);super.render(g,mx,my,delta);renderTooltip(g,mx,my);
    }
    @SubscribeEvent public static void clientSetup(FMLClientSetupEvent e){
        e.enqueueWork(()->MenuScreens.register(CaseMenus.OPENING.get(),CaseScreen::new));
    }
}
