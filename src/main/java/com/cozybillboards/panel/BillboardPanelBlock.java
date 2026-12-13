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
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

/** A billboard block: a printed picture with a wooden frame round the board. Lit when placed; right-click with an empty hand switches the backlight of the whole board. */
public class BillboardPanelBlock extends PanelBlock {

    public static final BooleanProperty LIT = BlockStateProperties.LIT;
    private final Ads.Ad picture;

    public BillboardPanelBlock(Properties properties, Ads.Ad picture) {
        super(properties, 16);
        this.picture = picture;
        registerDefaultState(defaultBlockState().setValue(LIT, true));   // lit as soon as it is placed
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return simpleCodec(p -> new BillboardPanelBlock(p, picture));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT);
    }

    @Override
    public Ads.Ad ad(BlockState state) {
        return picture;
    }

    @Override
    public boolean glowing(BlockState state) {
        return state.getValue(LIT);
    }

    @Override
    protected BlockState inherit(BlockState placed, BlockState neighbour) {
        return placed.setValue(LIT, neighbour.getValue(LIT));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            boolean lit = !state.getValue(LIT);
            for (BlockPos p : board(level, pos, state.getValue(FACING))) {
                level.setBlock(p, level.getBlockState(p).setValue(LIT, lit), Block.UPDATE_ALL);
            }
            level.playSound(null, pos, SoundEvents.LEVER_CLICK, SoundSource.BLOCKS, 0.4F, lit ? 0.8F : 0.6F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
