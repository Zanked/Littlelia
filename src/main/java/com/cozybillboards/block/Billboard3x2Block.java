package com.cozybillboards.block;

import com.mojang.serialization.MapCodec;

import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.properties.IntegerProperty;

/** A billboard three blocks wide and two blocks tall. */
public class Billboard3x2Block extends BillboardBlock {

    public static final IntegerProperty COL = IntegerProperty.create("col", 0, 2);
    public static final IntegerProperty ROW = IntegerProperty.create("row", 0, 1);
    public static final MapCodec<Billboard3x2Block> CODEC = simpleCodec(Billboard3x2Block::new);

    public Billboard3x2Block(Properties properties) {
        super(properties);
    }

    @Override
    public IntegerProperty colProperty() {
        return COL;
    }

    @Override
    public IntegerProperty rowProperty() {
        return ROW;
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }
}
