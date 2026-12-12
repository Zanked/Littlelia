package com.cozybillboards.client;

import com.cozybillboards.panel.Ads;
import com.cozybillboards.panel.PanelBlock;
import com.cozybillboards.panel.PanelBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;

import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Draws this panel's piece of its board's picture. The board is found by walking along the panel's row and column
 * (up to PanelBlock.MAX panels each way, looked up again every half second). The picture covers the whole board
 * keeping its shape: on a board of another shape the middle of the picture shows.
 */
public class PanelRenderer implements BlockEntityRenderer<PanelBlockEntity> {

    public PanelRenderer(BlockEntityRendererProvider.Context context) {
    }

    private static int run(Level level, PanelBlock block, BlockPos pos, Direction step, Direction f) {
        int n = 0;
        BlockPos p = pos.relative(step);
        while (n < PanelBlock.MAX && block.joins(level, p, f)) {
            n++;
            p = p.relative(step);
        }
        return n;
    }

    @Override
    public void render(PanelBlockEntity be, float partialTick, PoseStack pose, MultiBufferSource buffers,
                       int packedLight, int packedOverlay) {
        Level level = be.getLevel();
        BlockState state = be.getBlockState();
        if (level == null || !(state.getBlock() instanceof PanelBlock block)) return;
        Ads.Ad ad = block.ad(state);
        if (ad == null) return;

        Direction f = state.getValue(PanelBlock.FACING);
        long now = level.getGameTime();
        if (now - be.scanned >= 10 || now < be.scanned) {
            BlockPos pos = be.getBlockPos();
            Direction right = PanelBlock.toRight(f);
            be.left = run(level, block, pos, right.getOpposite(), f);
            be.right = run(level, block, pos, right, f);
            be.up = run(level, block, pos, Direction.UP, f);
            be.down = run(level, block, pos, Direction.DOWN, f);
            be.scanned = now;
        }
        float w = be.left + 1 + be.right;
        float h = be.up + 1 + be.down;

        // crop the picture to the board's shape (cover, no stretching)
        float us = 0, ue = 1, vs = 0, ve = 1;
        if (w / h >= ad.aspect()) {
            float k = (h / w) * ad.aspect();
            vs = 0.5F - k / 2;
            ve = 0.5F + k / 2;
        } else {
            float k = (w / h) / ad.aspect();
            us = 0.5F - k / 2;
            ue = 0.5F + k / 2;
        }
        float u0 = us + (ue - us) * be.left / w;
        float u1 = us + (ue - us) * (be.left + 1) / w;
        float vTop = vs + (ve - vs) * be.up / h;
        float vBot = vs + (ve - vs) * (be.up + 1) / h;
        int frame = ad.frames() > 1 ? (int) ((now / ad.ticksPerFrame()) % ad.frames()) : 0;
        vTop = (frame + vTop) / ad.frames();
        vBot = (frame + vBot) / ad.frames();

        pose.pushPose();
        // local space: origin at the block centre, +x = viewer's right, +y = up, +z = towards the viewer
        pose.translate(0.5, 0.5, 0.5);
        pose.mulPose(Axis.YP.rotationDegrees(-f.toYRot()));
        float z = -0.5F + block.depth() / 16F + 0.003F;
        PoseStack.Pose p = pose.last();

        if (block.glowing(state)) {
            VertexConsumer vc = buffers.getBuffer(RenderType.text(ad.texture()));
            int light = LightTexture.FULL_BRIGHT;
            vc.addVertex(p, -0.5F, -0.5F, z).setColor(255, 255, 255, 255).setUv(u0, vBot).setLight(light);
            vc.addVertex(p, 0.5F, -0.5F, z).setColor(255, 255, 255, 255).setUv(u1, vBot).setLight(light);
            vc.addVertex(p, 0.5F, 0.5F, z).setColor(255, 255, 255, 255).setUv(u1, vTop).setLight(light);
            vc.addVertex(p, -0.5F, 0.5F, z).setColor(255, 255, 255, 255).setUv(u0, vTop).setLight(light);
        } else {
            VertexConsumer vc = buffers.getBuffer(RenderType.entityCutoutNoCull(ad.texture()));
            vertex(vc, p, -0.5F, -0.5F, z, u0, vBot, packedLight);
            vertex(vc, p, 0.5F, -0.5F, z, u1, vBot, packedLight);
            vertex(vc, p, 0.5F, 0.5F, z, u1, vTop, packedLight);
            vertex(vc, p, -0.5F, 0.5F, z, u0, vTop, packedLight);
        }
        pose.popPose();
    }

    private static void vertex(VertexConsumer vc, PoseStack.Pose p, float x, float y, float z, float u, float v, int light) {
        vc.addVertex(p, x, y, z).setColor(255, 255, 255, 255).setUv(u, v)
                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(p, 0, 0, 1);
    }

    @Override
    public int getViewDistance() {
        return 128;
    }
}
