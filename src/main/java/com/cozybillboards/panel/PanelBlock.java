package com.cozybillboards.panel;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import javax.annotation.Nullable;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.ItemInteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * A full billboard block, connecting like MiniaTuria's facade blocks. Blocks of the same kind side by side and
 * above one another, facing the same way, join into one board of any shape: the frame is only drawn round the outside (UP, DOWN, LEFT, RIGHT say whether
 * a panel of the board is on that side, left and right as you look at it), and PanelRenderer spreads the picture
 * over the whole board, each panel drawing its own piece.
 *
 * Building: place blocks one by one like any block. A block placed against a block of the same kind takes its
 * facing, so it always joins the board. Clicking the front of a board with the same block puts the new one next
 * to it on the side you clicked nearest (left, right, top or bottom edge).
 */
public abstract class PanelBlock extends HorizontalDirectionalBlock implements EntityBlock {

    public static final BooleanProperty UP = BooleanProperty.create("up");
    public static final BooleanProperty DOWN = BooleanProperty.create("down");
    public static final BooleanProperty LEFT = BooleanProperty.create("left");
    public static final BooleanProperty RIGHT = BooleanProperty.create("right");
    /** Longest run of panels the renderer looks along, and largest board a click switches as one. */
    public static final int MAX = 32;

    private final int depth;
    private final VoxelShape north, south, east, west;

    protected PanelBlock(Properties properties, int depth) {
        super(properties);
        this.depth = depth;
        north = Block.box(0, 0, 16 - depth, 16, 16, 16);
        south = Block.box(0, 0, 0, 16, 16, depth);
        east = Block.box(0, 0, 0, depth, 16, 16);
        west = Block.box(16 - depth, 0, 0, 16, 16, 16);
        registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH)
                .setValue(UP, false).setValue(DOWN, false).setValue(LEFT, false).setValue(RIGHT, false));
    }

    /** Block depth in pixels (16 = full block); the picture sits on the front face. */
    public int depth() {
        return depth;
    }

    /** The picture this panel shows right now, or null for none. */
    @Nullable
    public abstract Ads.Ad ad(BlockState state);

    /** True when the picture should glow (full-bright, unaffected by darkness). */
    public abstract boolean glowing(BlockState state);

    /** Lets a new panel take on settings (the ad channel, the light) from the panel it joins. */
    protected BlockState inherit(BlockState placed, BlockState neighbour) {
        return placed;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, UP, DOWN, LEFT, RIGHT);
    }

    // ---------------------------------------------------------------- joining

    /** To your right as you look at the front of a panel facing f. */
    public static Direction toRight(Direction f) {
        return f.getCounterClockWise();
    }

    /** Is the block at pos a panel of the same board as one of this kind facing f? */
    public boolean joins(BlockGetter level, BlockPos pos, Direction f) {
        BlockState s = level.getBlockState(pos);
        return s.is(this) && s.getValue(FACING) == f;
    }

    protected BlockState connected(BlockState state, BlockGetter level, BlockPos pos) {
        Direction f = state.getValue(FACING);
        Direction right = toRight(f);
        return state.setValue(UP, joins(level, pos.above(), f))
                .setValue(DOWN, joins(level, pos.below(), f))
                .setValue(LEFT, joins(level, pos.relative(right.getOpposite()), f))
                .setValue(RIGHT, joins(level, pos.relative(right), f));
    }

    /** Every panel of the board that pos belongs to (at most MAX x MAX). */
    public List<BlockPos> board(BlockGetter level, BlockPos pos, Direction f) {
        Direction right = toRight(f);
        Direction[] dirs = {right, right.getOpposite(), Direction.UP, Direction.DOWN};
        List<BlockPos> out = new ArrayList<>();
        Set<BlockPos> seen = new HashSet<>();
        ArrayDeque<BlockPos> todo = new ArrayDeque<>();
        todo.add(pos);
        seen.add(pos);
        while (!todo.isEmpty() && out.size() < MAX * MAX) {
            BlockPos p = todo.poll();
            out.add(p);
            for (Direction d : dirs) {
                BlockPos n = p.relative(d);
                if (!seen.contains(n) && joins(level, n, f)) {
                    seen.add(n);
                    todo.add(n);
                }
            }
        }
        return out;
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext ctx) {
        Level level = ctx.getLevel();
        BlockPos pos = ctx.getClickedPos();
        // the front faces the player, unless placed against a block of the same kind: then it joins that board
        Direction f = ctx.getHorizontalDirection().getOpposite();
        BlockState against = level.getBlockState(pos.relative(ctx.getClickedFace().getOpposite()));
        if (against.is(this)) f = against.getValue(FACING);
        BlockState state = defaultBlockState().setValue(FACING, f);
        Direction right = toRight(f);
        for (Direction d : new Direction[] {right, right.getOpposite(), Direction.UP, Direction.DOWN}) {
            if (joins(level, pos.relative(d), f)) {
                state = inherit(state, level.getBlockState(pos.relative(d)));
                break;
            }
        }
        return connected(state, level, pos);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction dir, BlockState neighbor, LevelAccessor level,
                                     BlockPos pos, BlockPos neighborPos) {
        BlockState s = super.updateShape(state, dir, neighbor, level, pos, neighborPos);
        return s.is(this) ? connected(s, level, pos) : s;
    }

    /** Click the board's front with the same block: the new one goes next to it, on the side you clicked nearest. */
    @Override
    protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state, Level level, BlockPos pos,
                                              Player player, InteractionHand hand, BlockHitResult hit) {
        // Only an empty hand switches the board (useWithoutItem). With anything in hand the item is used as usual,
        // so blocks can be placed against the board without changing its picture.
        if (stack.isEmpty()) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        Direction f = state.getValue(FACING);
        if (!(stack.getItem() instanceof BlockItem bi) || bi.getBlock() != this || hit.getDirection() != f) {
            return ItemInteractionResult.SKIP_DEFAULT_BLOCK_INTERACTION;
        }
        Direction right = toRight(f);
        Vec3 at = hit.getLocation().subtract(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5);
        double du = at.x * right.getStepX() + at.z * right.getStepZ();
        double dv = at.y;
        Direction dir = Math.abs(du) >= Math.abs(dv)
                ? (du >= 0 ? right : right.getOpposite())
                : (dv >= 0 ? Direction.UP : Direction.DOWN);
        BlockPos target = pos.relative(dir);
        if (level.isOutsideBuildHeight(target) || !level.getBlockState(target).canBeReplaced()) {
            return ItemInteractionResult.FAIL;
        }
        if (!level.isClientSide) {
            BlockState placed = inherit(defaultBlockState().setValue(FACING, f), state);
            level.setBlock(target, connected(placed, level, target), Block.UPDATE_ALL);
            SoundType sound = placed.getSoundType(level, target, player);
            level.playSound(null, target, sound.getPlaceSound(), SoundSource.BLOCKS, (sound.getVolume() + 1) / 2, sound.getPitch() * 0.8F);
            stack.consume(1, player);
        }
        return ItemInteractionResult.sidedSuccess(level.isClientSide);
    }

    // ---------------------------------------------------------------- misc

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new PanelBlockEntity(pos, state);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(FACING)) {
            case SOUTH -> south;
            case EAST -> east;
            case WEST -> west;
            default -> north;
        };
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("tooltip.cozybillboards.panel").withStyle(ChatFormatting.GRAY));
    }
}
