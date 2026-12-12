package com.cozybillboards;

import java.util.ArrayList;
import java.util.List;

import com.cozybillboards.block.NeonSignBlock;
import com.cozybillboards.panel.Ads;
import com.cozybillboards.panel.BillboardPanelBlock;
import com.cozybillboards.panel.PanelBlock;
import com.cozybillboards.panel.PanelBlockEntity;
import com.cozybillboards.panel.ScreenPanelBlock;

import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(CozyBillboards.MODID)
public class CozyBillboards {
    public static final String MODID = "cozybillboards";

    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MODID);
    public static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, MODID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    /** Every item, in creative-tab order. */
    private static final List<DeferredItem<BlockItem>> TAB_ITEMS = new ArrayList<>();

    private static DeferredItem<BlockItem> item(String name, DeferredBlock<?> block) {
        DeferredItem<BlockItem> item = ITEMS.registerSimpleBlockItem(name, block);
        TAB_ITEMS.add(item);
        return item;
    }

    // ------------------------------------------------------------------ panels (billboards and LED screens)

    /** Every panel block; they share one block entity type. */
    private static final List<DeferredBlock<? extends PanelBlock>> PANELS = new ArrayList<>();

    private static BlockBehaviour.Properties billboardProps() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.WOOD)
                .strength(1.5F)
                .sound(SoundType.WOOD)
                .ignitedByLava()
                .lightLevel(s -> s.getValue(BlockStateProperties.LIT) ? 12 : 0);
    }

    private static DeferredBlock<BillboardPanelBlock> billboard(String name, Ads.Ad picture) {
        DeferredBlock<BillboardPanelBlock> block = BLOCKS.register(name, () -> new BillboardPanelBlock(billboardProps(), picture));
        PANELS.add(block);
        item(name, block);
        return block;
    }

    public static final DeferredBlock<BillboardPanelBlock> STRAWBERRY_MILK_BILLBOARD =
            billboard("strawberry_milk_billboard", Ads.STRAWBERRY_MILK);
    public static final DeferredBlock<BillboardPanelBlock> PIXEL_PIZZA_BILLBOARD =
            billboard("pixel_pizza_billboard", Ads.PIXEL_PIZZA);
    public static final DeferredBlock<BillboardPanelBlock> GOLDEN_CARROT_JUICE_BILLBOARD =
            billboard("golden_carrot_juice_billboard", Ads.GOLDEN_CARROT_JUICE);
    public static final DeferredBlock<BillboardPanelBlock> CLOUD_NINE_BILLBOARD =
            billboard("cloud_nine_billboard", Ads.CLOUD_NINE);
    public static final DeferredBlock<BillboardPanelBlock> MOCHI_CAT_FOOD_BILLBOARD =
            billboard("mochi_cat_food_billboard", Ads.MOCHI_CAT_FOOD);
    public static final DeferredBlock<BillboardPanelBlock> DIAMOND_DENTIST_BILLBOARD =
            billboard("diamond_dentist_billboard", Ads.DIAMOND_DENTIST);
    public static final DeferredBlock<BillboardPanelBlock> BEES_KNEES_BILLBOARD =
            billboard("bees_knees_billboard", Ads.BEES_KNEES);

    public static final DeferredBlock<ScreenPanelBlock> LED_SCREEN = BLOCKS.register("led_screen",
            () -> new ScreenPanelBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.COLOR_BLACK)
                    .strength(2.0F)
                    .sound(SoundType.METAL)
                    .lightLevel(s -> 11)));

    static {
        PANELS.add(LED_SCREEN);
        item("led_screen", LED_SCREEN);
    }

    @SuppressWarnings("DataFlowIssue")
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<PanelBlockEntity>> PANEL_BE =
            BLOCK_ENTITIES.register("panel", () -> BlockEntityType.Builder.of(PanelBlockEntity::new,
                    PANELS.stream().map(d -> (Block) d.get()).toArray(Block[]::new)).build(null));

    // ------------------------------------------------------------------ neon signs

    public static final String[] NEON_SIGNS = {"neon_open", "neon_cafe", "neon_heart", "neon_star", "neon_coffee"};

    private static DeferredBlock<NeonSignBlock> neon(String name) {
        DeferredBlock<NeonSignBlock> block = BLOCKS.register(name, () -> new NeonSignBlock(BlockBehaviour.Properties.of()
                .mapColor(MapColor.NONE)
                .strength(0.3F)
                .sound(SoundType.GLASS)
                .noOcclusion()
                .noCollission()
                .lightLevel(s -> s.getValue(NeonSignBlock.LIT) ? 9 : 0)));
        item(name, block);
        return block;
    }

    static {
        for (String name : NEON_SIGNS) neon(name);
    }

    // ------------------------------------------------------------------ creative tab

    /** A painting item that always hangs this variant (like the ones in the vanilla creative tab). */
    private static ItemStack painting(String id) {
        ItemStack stack = new ItemStack(Items.PAINTING);
        CompoundTag tag = new CompoundTag();
        tag.putString("id", "minecraft:painting");
        tag.putString("variant", MODID + ":" + id);
        stack.set(DataComponents.ENTITY_DATA, CustomData.of(tag));
        return stack;
    }

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.cozybillboards"))
                    .icon(() -> new ItemStack(STRAWBERRY_MILK_BILLBOARD.get()))
                    .displayItems((params, output) -> {
                        TAB_ITEMS.forEach(i -> output.accept(i.get()));
                        for (String id : Paintings.IDS) output.accept(painting(id));
                    })
                    .build());

    public CozyBillboards(IEventBus modEventBus, ModContainer modContainer) {
        BLOCKS.register(modEventBus);
        ITEMS.register(modEventBus);
        BLOCK_ENTITIES.register(modEventBus);
        TABS.register(modEventBus);
    }
}
