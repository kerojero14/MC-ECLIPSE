package dev.mceclipse.weaponcaseloot;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.minecraftforge.common.loot.IGlobalLootModifier;
import net.minecraftforge.common.loot.LootModifier;

/** Compatible with other mods' chest tables; excludes original covered tables. */
public final class CrossModChestModifier extends LootModifier {
    public static final Codec<CrossModChestModifier> CODEC = RecordCodecBuilder.create(inst ->
        codecStart(inst).apply(inst, CrossModChestModifier::new));

    public CrossModChestModifier(LootItemCondition[] conditions) { super(conditions); }

    @Override
    protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> loot, LootContext context) {
        ResourceLocation table = context.getQueriedLootTableId();
        if (table == null) return loot;
        String id = table.toString();
        if (!CrossModChestRules.eligible(id)) return loot;
        boolean vanilla = CrossModChestRules.isVanilla(id);

        if (!CrossModChestRules.handledByOriginal(id)
                && ModConfiguration.ENABLE_CHEST_LOOT.get()
                && ModConfiguration.LOOT_PROFILE.get() == ChestLootRules.LootProfile.MODERN
                && (vanilla || ModConfiguration.ENABLE_MODDED_CHEST_LOOT.get())) {
            int chance = vanilla ? ModConfiguration.EXTRA_VANILLA_CASE_PERCENT.get()
                                 : ModConfiguration.MODDED_CASE_PERCENT.get();
            if (ChestLootRules.drops(chance, context.getRandom()::nextInt)) {
                int edition = ChestLootRules.chooseEdition(ModConfiguration.editionWeights(),
                    context.getRandom()::nextInt);
                loot.add(new ItemStack(ModItems.CASES.get(edition).get()));
            }
        }
        if (!CrossModChestRules.handledByTierThree(id)
                && ModConfiguration.ENABLE_TIER_THREE_CHEST_LOOT.get()
                && (vanilla || ModConfiguration.ENABLE_MODDED_CHEST_LOOT.get())) {
            int bp = vanilla ? ModConfiguration.EXTRA_VANILLA_TIER3_BP.get()
                             : ModConfiguration.MODDED_TIER3_BP.get();
            if (TierThreeChestLootRules.drops(bp, context.getRandom()::nextInt))
                loot.add(new ItemStack(ModItems.TIER_THREE_CASE.get()));
        }
        return loot;
    }

    @Override public Codec<? extends IGlobalLootModifier> codec() { return CODEC; }
}
