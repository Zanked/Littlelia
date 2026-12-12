package com.cozybillboards.client;

import org.joml.Matrix4f;

import com.cozybillboards.screen.ScreenAds;
import com.cozybillboards.screen.ScreenBlock;
import com.cozybillboards.screen.ScreenBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;

import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** Draws the current ad over the whole screen rectangle, from its bottom-left panel. Always full-bright. */
public class ScreenRenderer implements BlockEntityRenderer<ScreenBlockEntity> {

    public ScreenRenderer(BlockEntityRendererProvider.Context context) {
    }

    @Override
    public void render(ScreenBlockEntity be, float partialTick, PoseStack pose, MultiBufferSource buffers,
                       int packedLight, int packedOverlay) {
        BlockState state = be.getBlockState();
        Level level = be.getLevel();
        if (level == null || !(state.getBlock() instanceof ScreenBlock)) return;
        int channel = state.getValue(ScreenBlock.CHANNEL);
        if (channel <= 0 || channel > ScreenAds.ADS.size()) return;

        Direction facing = state.getValue(ScreenBlock.FACING);
        BlockPos pos = be.getBlockPos();
        if (!ScreenBlock.isMaster(level, pos, facing)) return;

        int w = ScreenBlock.width(level, pos, facing);
        int h = ScreenBlock.height(level, pos, facing);
        ScreenAds.Ad ad = ScreenAds.ADS.get(channel - 1);

        // Fill the rectangle without stretching: crop the picture to the screen's shape.
        float u0 = 0, u1 = 1, v0 = 0, v1 = 1;
        float screenAspect = (float) w / h;
        if (screenAspect > ad.aspect()) {
            float visible = ad.aspect() / screenAspect;
            v0 = (1 - visible) / 2;
            v1 = v0 + visible;
        } else {
            float visible = screenAspect / ad.aspect();
            u0 = (1 - visible) / 2;
            u1 = u0 + visible;
        }
        int frame = (int) ((level.getGameTime() / ad.ticksPerFrame()) % ad.frames());
        float fv0 = (frame + v0) / ad.frames();
        float fv1 = (frame + v1) / ad.frames();

        pose.pushPose();
        // Local space: origin at the block centre, +x = viewer's right, +y = up, +z = towards the viewer.
        pose.translate(0.5, 0.5, 0.5);
        pose.mulPose(Axis.YP.rotationDegrees(-facing.toYRot()));

        float x0 = -0.5F, y0 = -0.5F, x1 = x0 + w, y1 = y0 + h;
        float z = -0.5F + ScreenBlock.DEPTH / 16F + 0.002F;

        Matrix4f m = pose.last().pose();
        VertexConsumer vc = buffers.getBuffer(RenderType.text(ad.texture()));
        int light = LightTexture.FULL_BRIGHT;
        vc.addVertex(m, x0, y0, z).setColor(255, 255, 255, 255).setUv(u0, fv1).setLight(light);
        vc.addVertex(m, x1, y0, z).setColor(255, 255, 255, 255).setUv(u1, fv1).setLight(light);
        vc.addVertex(m, x1, y1, z).setColor(255, 255, 255, 255).setUv(u1, fv0).setLight(light);
        vc.addVertex(m, x0, y1, z).setColor(255, 255, 255, 255).setUv(u0, fv0).setLight(light);
        pose.popPose();
    }

    @Override
    public boolean shouldRenderOffScreen(ScreenBlockEntity be) {
        return true; // the picture is much bigger than the block that draws it
    }

    @Override
    public int getViewDistance() {
        return 256;
    }

    @Override
    public AABB getRenderBoundingBox(ScreenBlockEntity be) {
        BlockPos p = be.getBlockPos();
        int r = ScreenBlock.MAX_SIZE;
        return new AABB(p.getX() - r, p.getY(), p.getZ() - r, p.getX() + r + 1, p.getY() + r + 1, p.getZ() + r + 1);
    }
}
