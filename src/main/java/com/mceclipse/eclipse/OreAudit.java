package com.mceclipse.eclipse;

import com.mojang.logging.LogUtils;
import net.minecraft.commands.Commands;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.placement.PlacedFeature;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.List;

/** Checks loaded Minecraft registries, datapack recipes and worldgen, not file names. */
final class OreAudit {
    private static final Logger LOG=LogUtils.getLogger();
    record Result(int blocks,int materials,int gear,int recipes,int worldgen,List<String> errors) {
        String summary() {
            return "ECLIPSE Ores audit: blocks="+blocks+
                ", material items="+materials+
                ", equipment="+gear+
                ", recipes="+recipes+
                ", placed ore features="+worldgen+
                ", errors="+errors.size();
        }
    }
    static Result verify(MinecraftServer server) {
        List<String> errors=new ArrayList<>();
        int blocks=0,materials=0,gear=0,recipes=0,features=0;
        Registry<PlacedFeature> placed=server.registryAccess().registryOrThrow(Registries.PLACED_FEATURE);
        for(OreTypes.Family family:EclipseMod.FAMILIES) {
            String name=family.name;
            if(ForgeRegistries.BLOCKS.getValue(id(name))!=null && ForgeRegistries.BLOCKS.getValue(id(name))!=Blocks.AIR)blocks++;
            else errors.add("unregistered ore "+name);
            if(family.deepslate!=null) {
                if(ForgeRegistries.BLOCKS.getValue(id(name+"_deepslate"))!=Blocks.AIR)blocks++;
                else errors.add("unregistered deepslate "+name);
            }
            for(String suffix:new String[]{"_raw","_ingot"}) {
                if(ForgeRegistries.ITEMS.getValue(id(name+suffix))!=Items.AIR)materials++;
                else errors.add("missing material "+name+suffix);
            }
            if(family.refined!=null) {
                if(ForgeRegistries.ITEMS.getValue(id("refined_"+name+"_ingot"))!=Items.AIR)materials++;
                else errors.add("missing refined "+name);
                if(server.getRecipeManager().byKey(id("refining/refined_"+name+"_ingot")).isPresent())recipes++;
                else errors.add("missing refinement recipe "+name);
            }
            for(OreTypes.Kind kind:OreTypes.Kind.values()) {
                String item=name+"_"+kind.suffix;
                if(ForgeRegistries.ITEMS.getValue(id(item))!=Items.AIR)gear++;
                else errors.add("unregistered gear "+item);
                if(server.getRecipeManager().byKey(id("gear/"+item)).isPresent())recipes++;
                else errors.add("missing crafting recipe "+item);
            }
            if(server.getRecipeManager().byKey(id("cooking/smelt_"+name+"_raw_to_"+name+"_ingot")).isPresent())
                recipes++;
            else errors.add("missing smelting recipe "+name);
            if(placed.containsKey(id(name)))features++;
            else errors.add("missing loaded ore worldgen "+name);
        }
        for(String name:EclipseMod.CASE_NAMES)
            if(ForgeRegistries.ITEMS.getValue(id(name))==Items.AIR)errors.add("missing case "+name);
        for(String name:new String[]{"case_open","reel_tick","reel_slow","reward","legendary_reward","mythic_reward"})
            if(ForgeRegistries.SOUND_EVENTS.getValue(id(name))==null)errors.add("missing registered sound "+name);
        if(!BuiltInRegistries.CREATIVE_MODE_TAB.containsKey(id("ores_and_cases")))
            errors.add("missing ECLIPSE creative tab");
        if(blocks!=65)errors.add("expected 65 blocks");
        if(gear!=420)errors.add("expected 420 gear items");
        if(features!=42)errors.add("expected 42 worldgen features");
        return new Result(blocks,materials,gear,recipes,features,errors);
    }
    private static ResourceLocation id(String path) {
        return new ResourceLocation(EclipseMod.ID,path);
    }
    @SubscribeEvent
    public void onServerStarted(ServerStartedEvent event) {
        Result result=verify(event.getServer());
        if(result.errors().isEmpty())LOG.info("{} [PASS]",result.summary());
        else {
            LOG.error("{} [FAILED]",result.summary());
            for(String error:result.errors())LOG.error("ECLIPSE audit: {}",error);
        }
    }
    @SubscribeEvent
    public void commands(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("eclipseores")
            .then(Commands.literal("audit").executes(ctx->{
                Result report=verify(ctx.getSource().getServer());
                if(report.errors().isEmpty()) {
                    ctx.getSource().sendSuccess(()->Component.literal(report.summary()+" PASS"),false);
                    return 1;
                }
                ctx.getSource().sendFailure(Component.literal(report.summary()+" FAIL: "+String.join("; ",report.errors().subList(0,Math.min(5,report.errors().size())))));
                return 0;
            })));
    }
}
