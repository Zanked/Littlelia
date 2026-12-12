package com.cozybillboards.panel;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;

/**
 * An LED screen block. Right-click: the whole screen switches to the next ad (sneak + right-click: previous).
 * Channel 0 is "off".
 */
public class ScreenPanelBlock extends PanelBlock {

    public static final IntegerProperty CHANNEL = IntegerProperty.create("channel", 0, Ads.SCREEN_COUNT);
    public static final MapCodec<ScreenPanelBlock> CODEC = simpleCodec(ScreenPanelBlock::new);

    public ScreenPanelBlock(Properties properties) {
        super(properties, 16);
        registerDefaultState(defaultBlockState().setValue(CHANNEL, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(CHANNEL);
    }

    @Override
    public Ads.Ad ad(BlockState state) {
        int ch = state.getValue(CHANNEL);
        return ch > 0 && ch <= Ads.SCREEN.size() ? Ads.SCREEN.get(ch - 1) : null;
    }

    @Override
    public boolean glowing(BlockState state) {
        return true;
    }

    @Override
    protected BlockState inherit(BlockState placed, BlockState neighbour) {
        return placed.setValue(CHANNEL, neighbour.getValue(CHANNEL));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            int total = Ads.SCREEN_COUNT + 1;
            int next = (state.getValue(CHANNEL) + (player.isShiftKeyDown() ? total - 1 : 1)) % total;
            for (BlockPos p : board(level, pos, state.getValue(FACING))) {
                level.setBlock(p, level.getBlockState(p).setValue(CHANNEL, next), Block.UPDATE_ALL);
            }
            level.playSound(null, pos, SoundEvents.STONE_BUTTON_CLICK_ON, SoundSource.BLOCKS, 0.4F, next == 0 ? 0.7F : 1.3F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
