package com.cozybillboards;

import com.cozybillboards.block.Billboard3x2Block;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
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
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    private static BlockBehaviour.Properties billboardProps() {
        return BlockBehaviour.Properties.of()
                .mapColor(MapColor.WOOD)
                .strength(1.0F)
                .sound(SoundType.WOOD)
                .noOcclusion()
                .ignitedByLava()
                .pushReaction(PushReaction.BLOCK); // pistons must not tear a board apart
    }

    public static final DeferredBlock<Billboard3x2Block> STRAWBERRY_MILK_BILLBOARD =
            BLOCKS.register("strawberry_milk_billboard", () -> new Billboard3x2Block(billboardProps()));

    public static final DeferredItem<BlockItem> STRAWBERRY_MILK_BILLBOARD_ITEM =
            ITEMS.registerSimpleBlockItem("strawberry_milk_billboard", STRAWBERRY_MILK_BILLBOARD);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> TAB = TABS.register("main",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.cozybillboards"))
                    .icon(() -> new ItemStack(STRAWBERRY_MILK_BILLBOARD_ITEM.get()))
                    .displayItems((params, output) -> output.accept(STRAWBERRY_MILK_BILLBOARD_ITEM.get()))
                    .build());

    public CozyBillboards(IEventBus modEventBus, ModContainer modContainer) {
        BLOCKS.register(modEventBus);
        ITEMS.register(modEventBus);
        TABS.register(modEventBus);
    }
}
