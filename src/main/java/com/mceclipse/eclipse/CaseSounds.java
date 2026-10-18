package com.mceclipse.eclipse;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/** Client-side sound cues for the ECLIPSE case roulette.
 * All six cues are registered on both physical sides; playback happens only in the UI.
 */
public final class CaseSounds {
    private CaseSounds() {}
    public static final DeferredRegister<SoundEvent> SOUNDS =
        DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, EclipseMod.ID);

    public static final RegistryObject<SoundEvent> CASE_OPEN = register("case_open");
    public static final RegistryObject<SoundEvent> REEL_TICK = register("reel_tick");
    public static final RegistryObject<SoundEvent> REEL_SLOW = register("reel_slow");
    public static final RegistryObject<SoundEvent> REWARD = register("reward");
    public static final RegistryObject<SoundEvent> LEGENDARY_REWARD = register("legendary_reward");
    public static final RegistryObject<SoundEvent> MYTHIC_REWARD = register("mythic_reward");

    private static RegistryObject<SoundEvent> register(String id) {
        return SOUNDS.register(id, () ->
            SoundEvent.createVariableRangeEvent(new ResourceLocation(EclipseMod.ID, id)));
    }
}
