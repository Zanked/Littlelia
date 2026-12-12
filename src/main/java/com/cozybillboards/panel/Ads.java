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
    public static final Ad PIXEL_PIZZA = new Ad("pixel_pizza", 1, 1, 3F / 2F);
    public static final Ad GOLDEN_CARROT_JUICE = new Ad("golden_carrot_juice", 1, 1, 3F / 2F);
    public static final Ad CLOUD_NINE = new Ad("cloud_nine", 1, 1, 4F / 2F);
    public static final Ad MOCHI_CAT_FOOD = new Ad("mochi_cat_food", 1, 1, 2F / 2F);
    public static final Ad DIAMOND_DENTIST = new Ad("diamond_dentist", 1, 1, 3F / 2F);
    public static final Ad BEES_KNEES = new Ad("bees_knees", 1, 1, 2F / 3F);

    /** What LED screens can play: channel N shows SCREEN.get(N). */
    public static final List<Ad> SCREEN = List.of(
            new Ad("fizzberry_soda", 4, 6, 2.0F),
            new Ad("moonlit_theater", 4, 5, 2.0F),
            new Ad("cafe_lumiere", 4, 8, 2.0F),
            new Ad("welcome_littlelia", 4, 7, 2.0F),
            new Ad("retro_arcade", 4, 5, 2.0F),
            new Ad("cloud_nine_flight", 4, 7, 2.0F),
            new Ad("littlelia_news", 4, 6, 2.0F),
            new Ad("pizza_pull", 4, 6, 2.0F));

    /** Must equal SCREEN.size(). */
    public static final int SCREEN_COUNT = 8;

    private Ads() {
    }
}
