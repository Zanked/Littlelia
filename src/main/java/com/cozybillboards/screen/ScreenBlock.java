package com.cozybillboards.screen;

import javax.annotation.Nullable;

import com.mojang.serialization.MapCodec;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * An LED screen panel. Screen panels placed side by side (same facing) form one rectangle,
 * and the bottom-left panel draws one ad stretched over the whole rectangle.
 * Right-click: next ad (sneak + right-click: previous). Channel 0 = screen off.
 */
public class ScreenBlock extends HorizontalDirectionalBlock implements EntityBlock {

    public static final IntegerProperty CHANNEL = IntegerProperty.create("channel", 0, ScreenAds.COUNT);
    public static final MapCodec<ScreenBlock> CODEC = simpleCodec(ScreenBlock::new);
    /** Largest screen side, in blocks. */
    public static final int MAX_SIZE = 24;
    /** Panel depth in pixels; the picture sits on its front face. */
    public static final int DEPTH = 3;

    private static final VoxelShape SHAPE_NORTH = Block.box(0, 0, 16 - DEPTH, 16, 16, 16);
    private static final VoxelShape SHAPE_SOUTH = Block.box(0, 0, 0, 16, 16, DEPTH);
    private static final VoxelShape SHAPE_EAST = Block.box(0, 0, 0, DEPTH, 16, 16);
    private static final VoxelShape SHAPE_WEST = Block.box(16 - DEPTH, 0, 0, 16, 16, 16);

    public ScreenBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(CHANNEL, 0));
    }

    @Override
    protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, CHANNEL);
    }

    // ---------------------------------------------------------------- rectangle helpers

    public static Direction rightOf(Direction facing) {
        return facing.getCounterClockWise();
    }

    public static boolean isScreen(BlockState state, Direction facing) {
        return state.getBlock() instanceof ScreenBlock && state.getValue(FACING) == facing;
    }

    /** True when this panel is the bottom-left corner of its screen. */
    public static boolean isMaster(BlockGetter level, BlockPos pos, Direction facing) {
        return !isScreen(level.getBlockState(pos.relative(rightOf(facing).getOpposite())), facing)
                && !isScreen(level.getBlockState(pos.below()), facing);
    }

    /** Walks left, then down, to the bottom-left panel. */
    public static BlockPos findMaster(BlockGetter level, BlockPos pos, Direction facing) {
        Direction left = rightOf(facing).getOpposite();
        BlockPos p = pos;
        for (int i = 0; i < MAX_SIZE && isScreen(level.getBlockState(p.relative(left)), facing); i++) p = p.relative(left);
        for (int i = 0; i < MAX_SIZE && isScreen(level.getBlockState(p.below()), facing); i++) p = p.below();
        return p;
    }

    public static int width(BlockGetter level, BlockPos master, Direction facing) {
        Direction right = rightOf(facing);
        int w = 1;
        while (w < MAX_SIZE && isScreen(level.getBlockState(master.relative(right, w)), facing)) w++;
        return w;
    }

    public static int height(BlockGetter level, BlockPos master, Direction facing) {
        int h = 1;
        while (h < MAX_SIZE && isScreen(level.getBlockState(master.above(h)), facing)) h++;
        return h;
    }

    // ---------------------------------------------------------------- placement & interaction

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        Direction clicked = ctx.getClickedFace();
        Direction facing = clicked.getAxis().isHorizontal() ? clicked : ctx.getHorizontalDirection().getOpposite();
        BlockState state = defaultBlockState().setValue(FACING, facing);
        // A new panel joins the screen next to it and shows the same ad.
        BlockPos pos = ctx.getClickedPos();
        Direction right = rightOf(facing);
        for (Direction d : new Direction[] {right, right.getOpposite(), Direction.UP, Direction.DOWN}) {
            BlockState n = ctx.getLevel().getBlockState(pos.relative(d));
            if (isScreen(n, facing)) return state.setValue(CHANNEL, n.getValue(CHANNEL));
        }
        return state;
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            Direction facing = state.getValue(FACING);
            int total = ScreenAds.COUNT + 1;
            int next = (state.getValue(CHANNEL) + (player.isShiftKeyDown() ? total - 1 : 1)) % total;
            BlockPos master = findMaster(level, pos, facing);
            int w = width(level, master, facing);
            int h = height(level, master, facing);
            Direction right = rightOf(facing);
            for (int y = 0; y < h; y++) {
                for (int x = 0; x < w; x++) {
                    BlockPos p = master.relative(right, x).above(y);
                    BlockState s = level.getBlockState(p);
                    if (isScreen(s, facing)) level.setBlock(p, s.setValue(CHANNEL, next), Block.UPDATE_ALL);
                }
            }
            level.playSound(null, pos, SoundEvents.STONE_BUTTON_CLICK_ON, SoundSource.BLOCKS, 0.4F, next == 0 ? 0.7F : 1.3F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    // ---------------------------------------------------------------- misc

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new ScreenBlockEntity(pos, state);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case SOUTH -> SHAPE_SOUTH;
            case EAST -> SHAPE_EAST;
            case WEST -> SHAPE_WEST;
            default -> SHAPE_NORTH;
        };
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }
}
