package com.cozybillboards.block;

import java.util.List;

import javax.annotation.Nullable;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A wall billboard made of several blocks that together show one picture.
 *
 * Every block stores which tile of the picture it is (COL from the viewer's left, ROW from the bottom).
 * The item places the whole board at once; breaking any tile removes the whole board.
 * Right-click with an empty hand switches the backlight of the whole board on or off.
 * Subclasses only choose the size by providing the two properties.
 */
public abstract class BillboardBlock extends HorizontalDirectionalBlock {

    public static final BooleanProperty LIT = BlockStateProperties.LIT;

    // Thin panel (2 px) pressed against the wall behind it.
    private static final VoxelShape SHAPE_NORTH = Block.box(0, 0, 14, 16, 16, 16);
    private static final VoxelShape SHAPE_SOUTH = Block.box(0, 0, 0, 16, 16, 2);
    private static final VoxelShape SHAPE_EAST = Block.box(0, 0, 0, 2, 16, 16);
    private static final VoxelShape SHAPE_WEST = Block.box(14, 0, 0, 16, 16, 16);

    protected BillboardBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any()
                .setValue(FACING, Direction.NORTH)
                .setValue(colProperty(), 0)
                .setValue(rowProperty(), 0)
                .setValue(LIT, false));
    }

    /** Column of the tile, 0 = leftmost as seen by someone looking at the picture. */
    public abstract IntegerProperty colProperty();

    /** Row of the tile, 0 = bottom. */
    public abstract IntegerProperty rowProperty();

    public int width() {
        return colProperty().getPossibleValues().size();
    }

    public int height() {
        return rowProperty().getPossibleValues().size();
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, colProperty(), rowProperty(), LIT);
    }

    // ---------------------------------------------------------------- geometry helpers

    /** Direction that is "to the right" for a viewer looking at a picture facing {@code facing}. */
    private static Direction rightOf(Direction facing) {
        return facing.getCounterClockWise();
    }

    /** Position of tile (col,row) given the position of the bottom-left tile. */
    private static BlockPos tilePos(BlockPos origin, Direction facing, int col, int row) {
        return origin.relative(rightOf(facing), col).above(row);
    }

    /** Bottom-left tile position, starting from any tile of the board. */
    private BlockPos originOf(BlockPos pos, BlockState state) {
        Direction facing = state.getValue(FACING);
        return pos.relative(rightOf(facing).getOpposite(), state.getValue(colProperty()))
                .below(state.getValue(rowProperty()));
    }

    // ---------------------------------------------------------------- placement

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        Direction clicked = ctx.getClickedFace();
        // Clicking a wall hangs the board on it; otherwise it faces the player.
        Direction facing = clicked.getAxis().isHorizontal() ? clicked : ctx.getHorizontalDirection().getOpposite();

        // The block you place becomes the bottom-middle tile: the board grows up and to both sides.
        int startCol = width() / 2;
        BlockPos placed = ctx.getClickedPos();
        BlockPos origin = placed.relative(rightOf(facing).getOpposite(), startCol);
        Level level = ctx.getLevel();

        for (int row = 0; row < height(); row++) {
            for (int col = 0; col < width(); col++) {
                BlockPos p = tilePos(origin, facing, col, row);
                if (p.equals(placed)) continue;
                if (level.isOutsideBuildHeight(p) || !level.getWorldBorder().isWithinBounds(p)
                        || !level.getBlockState(p).canBeReplaced(ctx)) {
                    return null; // not enough room: nothing is placed
                }
            }
        }
        return defaultBlockState()
                .setValue(FACING, facing)
                .setValue(colProperty(), startCol)
                .setValue(rowProperty(), 0);
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        if (level.isClientSide) return;

        Direction facing = state.getValue(FACING);
        BlockPos origin = originOf(pos, state);
        // Bottom-left to top-right, so each new tile only touches tiles that are already correct.
        for (int row = 0; row < height(); row++) {
            for (int col = 0; col < width(); col++) {
                BlockPos p = tilePos(origin, facing, col, row);
                if (p.equals(pos)) continue;
                level.setBlock(p, state.setValue(colProperty(), col).setValue(rowProperty(), row), Block.UPDATE_ALL);
            }
        }
    }

    // ---------------------------------------------------------------- backlight

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide) {
            boolean lit = !state.getValue(LIT);
            Direction facing = state.getValue(FACING);
            BlockPos origin = originOf(pos, state);
            for (int row = 0; row < height(); row++) {
                for (int col = 0; col < width(); col++) {
                    BlockPos p = tilePos(origin, facing, col, row);
                    BlockState s = level.getBlockState(p);
                    if (s.is(this)) level.setBlock(p, s.setValue(LIT, lit), Block.UPDATE_ALL);
                }
            }
            level.playSound(null, pos, SoundEvents.LEVER_CLICK, SoundSource.BLOCKS, 0.4F, lit ? 0.8F : 0.6F);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    // ---------------------------------------------------------------- staying together

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighborState,
                                     LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        Direction facing = state.getValue(FACING);
        Direction right = rightOf(facing);
        int col = state.getValue(colProperty());
        int row = state.getValue(rowProperty());

        int expectCol = col;
        int expectRow = row;
        boolean partOfBoard;
        if (direction == right) {
            partOfBoard = col < width() - 1;
            expectCol = col + 1;
        } else if (direction == right.getOpposite()) {
            partOfBoard = col > 0;
            expectCol = col - 1;
        } else if (direction == Direction.UP) {
            partOfBoard = row < height() - 1;
            expectRow = row + 1;
        } else if (direction == Direction.DOWN) {
            partOfBoard = row > 0;
            expectRow = row - 1;
        } else {
            partOfBoard = false;
        }

        if (partOfBoard) {
            boolean intact = neighborState.is(this)
                    && neighborState.getValue(FACING) == facing
                    && neighborState.getValue(colProperty()) == expectCol
                    && neighborState.getValue(rowProperty()) == expectRow;
            if (!intact) {
                // A neighbouring tile is gone: this tile goes too, and so on through the board.
                return Blocks.AIR.defaultBlockState();
            }
        }
        return super.updateShape(state, direction, neighborState, level, pos, neighborPos);
    }

    // ---------------------------------------------------------------- shape, rotation, tooltip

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

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.cozybillboards.size", width(), height())
                .withStyle(ChatFormatting.GRAY));
    }
}
