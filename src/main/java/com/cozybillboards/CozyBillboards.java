package com.cozybillboards;

import java.util.ArrayList;
import java.util.List;

import com.cozybillboards.block.Billboard3x2Block;
import com.cozybillboards.block.NeonSignBlock;
import com.cozybillboards.screen.ScreenBlock;
import com.cozybillboards.screen.ScreenBlockEntity;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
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

    // ------------------------------------------------------------------ billboards

    private static BlockBehaviour.Properties billboardProps() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.WOOD)
                .strength(1.0F)
                .sound(SoundType.WOOD)
                .noOcclusion()
                .ignitedByLava()
                .lightLevel(s -> s.getValue(BlockStateProperties.LIT) ? 12 : 0)
                .pushReaction(PushReaction.BLOCK); // pistons must not tear a board apart
    }

    public static final DeferredBlock<Billboard3x2Block> STRAWBERRY_MILK_BILLBOARD =
            BLOCKS.register("strawberry_milk_billboard", () -> new Billboard3x2Block(billboardProps()));
    public static final DeferredItem<BlockItem> STRAWBERRY_MILK_BILLBOARD_ITEM =
            item("strawberry_milk_billboard", STRAWBERRY_MILK_BILLBOARD);

    // ------------------------------------------------------------------ LED screens

    public static final DeferredBlock<ScreenBlock> LED_SCREEN = BLOCKS.register("led_screen",
            () -> new ScreenBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.COLOR_BLACK)
                    .strength(1.5F)
                    .sound(SoundType.METAL)
                    .noOcclusion()
                    .lightLevel(s -> s.getValue(ScreenBlock.CHANNEL) > 0 ? 11 : 0)));
    public static final DeferredItem<BlockItem> LED_SCREEN_ITEM = item("led_screen", LED_SCREEN);

    @SuppressWarnings("DataFlowIssue")
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<ScreenBlockEntity>> SCREEN_BE =
            BLOCK_ENTITIES.register("led_screen",
                    () -> BlockEntityType.Builder.of(ScreenBlockEntity::new, LED_SCREEN.get()).build(null));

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

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.cozybillboards"))
                    .icon(() -> new ItemStack(STRAWBERRY_MILK_BILLBOARD_ITEM.get()))
                    .displayItems((params, output) -> TAB_ITEMS.forEach(i -> output.accept(i.get())))
                    .build());

    public CozyBillboards(IEventBus modEventBus, ModContainer modContainer) {
        BLOCKS.register(modEventBus);
        ITEMS.register(modEventBus);
        BLOCK_ENTITIES.register(modEventBus);
        TABS.register(modEventBus);
    }
}
