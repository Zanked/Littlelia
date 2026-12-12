package com.cozybillboards.panel;

import com.cozybillboards.CozyBillboards;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Gives a panel its renderer. Keeps, client side only, how many panels of its board lie each way. */
public class PanelBlockEntity extends BlockEntity {
    public int left, right, up, down;
    public long scanned = Long.MIN_VALUE;

    public PanelBlockEntity(BlockPos pos, BlockState state) {
        super(CozyBillboards.PANEL_BE.get(), pos, state);
    }
}
