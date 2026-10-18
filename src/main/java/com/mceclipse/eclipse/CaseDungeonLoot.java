package com.mceclipse.eclipse;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.minecraftforge.common.loot.IGlobalLootModifier;
import net.minecraftforge.common.loot.LootModifier;
import net.minecraftforge.registries.*;

/** Roll an extra in-game Mystery Case for selected chest loot tables. */
public final class CaseDungeonLoot extends LootModifier {
    private final String caseName;
    private final float chance;
    public static final Codec<CaseDungeonLoot> CODEC = RecordCodecBuilder.create(instance ->
        codecStart(instance).and(instance.group(
            Codec.STRING.fieldOf("case").forGetter(m -> m.caseName),
            Codec.FLOAT.fieldOf("chance").forGetter(m -> m.chance)
        )).apply(instance,CaseDungeonLoot::new));
    public static final DeferredRegister<Codec<? extends IGlobalLootModifier>> SERIALIZERS =
        DeferredRegister.create(ForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS,EclipseMod.ID);
    public static final RegistryObject<Codec<? extends IGlobalLootModifier>> CHEST =
        SERIALIZERS.register("chest_case",()->CODEC);

    private CaseDungeonLoot(LootItemCondition[] conditions,String caseName,float chance){
        super(conditions);
        this.caseName=caseName;
        this.chance=Math.max(0f,Math.min(1f,chance));
    }
    @Override protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> loot,LootContext ctx) {
        if(ctx.getRandom().nextFloat() < chance) {
            String key=caseName.endsWith("_case")?caseName:caseName+"_case";
            RegistryObject<net.minecraft.world.item.Item> item=EclipseMod.CASES.get(key);
            if(item!=null)loot.add(new ItemStack(item.get()));
        }
        return loot;
    }
    @Override public Codec<? extends IGlobalLootModifier> codec(){return CHEST.get();}
}
