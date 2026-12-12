package com.cozybillboards.panel;

import java.util.List;

import com.cozybillboards.CozyBillboards;

import net.minecraft.resources.ResourceLocation;

/** Pictures shown on panels. Textures live in textures/ad/, animation frames stacked vertically. */
public final class Ads {

    /**
     * @param id            texture name in textures/ad/
     * @param frames        frames stacked vertically (1 = still picture)
     * @param ticksPerFrame how long each frame stays (20 ticks = 1 second)
     * @param aspect        width / height of one frame
     */
    public record Ad(String id, int frames, int ticksPerFrame, float aspect) {
        public ResourceLocation texture() {
            return ResourceLocation.fromNamespaceAndPath(CozyBillboards.MODID, "textures/ad/" + id + ".png");
        }
    }

    public static final Ad STRAWBERRY_MILK = new Ad("strawberry_milk", 1, 1, 1.5F);

    /** What LED screens can play. Channel 0 is "off", channel N shows SCREEN.get(N - 1). */
    public static final List<Ad> SCREEN = List.of(
            new Ad("fizzberry_soda", 4, 6, 2.0F),
            new Ad("moonlit_theater", 4, 5, 2.0F),
            new Ad("cafe_lumiere", 4, 8, 2.0F),
            new Ad("welcome_littlelia", 4, 7, 2.0F));

    /** Must equal SCREEN.size(). */
    public static final int SCREEN_COUNT = 4;

    private Ads() {
    }
}
