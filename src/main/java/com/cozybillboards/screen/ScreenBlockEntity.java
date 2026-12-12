package com.cozybillboards.screen;

import com.cozybillboards.CozyBillboards;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Holds no data: it only gives the screen a renderer. The ad channel lives in the block state. */
public class ScreenBlockEntity extends BlockEntity {
    public ScreenBlockEntity(BlockPos pos, BlockState state) {
        super(CozyBillboards.SCREEN_BE.get(), pos, state);
    }
}
