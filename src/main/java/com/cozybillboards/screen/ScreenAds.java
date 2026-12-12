package com.cozybillboards.screen;

import java.util.List;

import com.cozybillboards.CozyBillboards;

import net.minecraft.resources.ResourceLocation;

/** The ads an LED screen can show. Channel 0 is "off", channel N shows ADS.get(N - 1). */
public final class ScreenAds {

    /**
     * @param id            texture name in textures/screen/
     * @param frames        frames stacked vertically in the texture
     * @param ticksPerFrame how long each frame stays on screen (20 ticks = 1 second)
     * @param aspect        width / height of one frame
     */
    public record Ad(String id, int frames, int ticksPerFrame, float aspect) {
        public ResourceLocation texture() {
            return ResourceLocation.fromNamespaceAndPath(CozyBillboards.MODID, "textures/screen/" + id + ".png");
        }
    }

    public static final List<Ad> ADS = List.of(
            new Ad("fizzberry_soda", 4, 6, 2.0F),
            new Ad("moonlit_theater", 4, 5, 2.0F),
            new Ad("cafe_lumiere", 4, 8, 2.0F),
            new Ad("welcome_littlelia", 4, 7, 2.0F));

    /** Number of ad channels (not counting "off"). Must match ScreenBlock.CHANNEL's maximum. */
    public static final int COUNT = 4;

    private ScreenAds() {
    }
}
