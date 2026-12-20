package dev.jasmine.carrybabyanimals.neoforge.client.render;

import com.google.common.reflect.TypeToken;
import dev.jasmine.carrybabyanimals.client.config.ClientCarryVisualConfig;
import dev.jasmine.carrybabyanimals.client.config.ClientCarryVisualConfigManager;
import dev.jasmine.carrybabyanimals.client.render.CarriedBabyPlacement;
import dev.jasmine.carrybabyanimals.client.render.CarriedBabyReactionRegistry;
import dev.jasmine.carrybabyanimals.client.render.CarriedBabySizeBucket;
import dev.jasmine.carrybabyanimals.client.render.CarriedBabySizeClassifier;
import dev.jasmine.carrybabyanimals.client.render.CarriedBabySleepyVisualPhase;
import dev.jasmine.carrybabyanimals.client.render.CarriedBabyVisualFrame;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.entity.state.FelineRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.state.level.LevelRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.util.context.ContextKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ExtractLevelRenderStateEvent;
import net.neoforged.neoforge.client.event.RenderLivingEvent;
import net.neoforged.neoforge.client.event.SubmitCustomGeometryEvent;
import net.neoforged.neoforge.client.renderstate.RegisterRenderStateModifiersEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;

public final class NeoForgeCarriedBabyRenderer {
    private static final ContextKey<List<EntityRenderState>> CARRIED_BABIES =
            new ContextKey<>(Identifier.fromNamespaceAndPath("carrybabyanimals", "carried_babies"));
    private static final int LOCAL_SLEEPY_VISUAL_DELAY_TICKS = 1200;
    private static final int LOCAL_ASLEEP_VISUAL_DELAY_TICKS = 160;

    private NeoForgeCarriedBabyRenderer() {
    }

    public static void registerRenderStateModifiers(RegisterRenderStateModifiersEvent event) {
        event.registerEntityModifier(
                new TypeToken<LivingEntityRenderer<LivingEntity, LivingEntityRenderState, ?>>() {},
                (LivingEntity entity, LivingEntityRenderState renderState) ->
                renderState.setRenderData(
                        NeoForgeCarriedBabyRenderState.SUPPRESS_VANILLA_RENDER,
                        NeoForgeCarriedBabyRenderState.isCarriedBaby(entity.getId())
                )
        );
    }

    public static void suppressVanillaCarriedBabyRender(RenderLivingEvent.Pre<?, ?, ?> event) {
        if (Boolean.TRUE.equals(event.getRenderState().getRenderData(
                NeoForgeCarriedBabyRenderState.SUPPRESS_VANILLA_RENDER
        ))) {
            event.setCanceled(true);
        }
    }

    public static void extractCarriedBabies(ExtractLevelRenderStateEvent event) {
        event.getRenderState().setRenderData(
                CARRIED_BABIES, extractCarriedBabies(event.getLevel(), event.getRenderState(), event.getDeltaTracker())
        );
    }

    private static List<EntityRenderState> extractCarriedBabies(
            ClientLevel level, LevelRenderState levelRenderState, DeltaTracker deltaTracker
    ) {
        Minecraft client = Minecraft.getInstance();
        if (levelRenderState.cameraRenderState == null) {
            return List.of();
        }
        NeoForgeCarriedBabyRenderState.rememberLevel(level, entityId -> level.getEntity(entityId) != null);

        Vec3 cameraPosition = levelRenderState.cameraRenderState.pos;
        if (cameraPosition == null) {
            return List.of();
        }

        NeoForgeCarriedBabyRenderState.pruneMissingEntities(entityId -> level.getEntity(entityId) != null);
        Map<Integer, Integer> carriedBabies = NeoForgeCarriedBabyRenderState.carriedBabies();
        if (carriedBabies.isEmpty()) {
            return List.of();
        }

        float tickDelta = deltaTracker.getGameTimeDeltaPartialTick(false);
        EntityRenderDispatcher dispatcher = client.getEntityRenderDispatcher();
        ClientCarryVisualConfig visualConfig = ClientCarryVisualConfigManager.config();
        List<EntityRenderState> extractedStates = new ArrayList<>();
        for (Map.Entry<Integer, Integer> entry : carriedBabies.entrySet()) {
            Entity baby = level.getEntity(entry.getKey());
            Entity carrier = level.getEntity(entry.getValue());
            if (baby == null || carrier == null || baby == carrier || !baby.isAlive() || !carrier.isAlive()) {
                NeoForgeCarriedBabyRenderState.clear(entry.getKey());
                continue;
            }

            CarriedBabyVisualFrame frame = visualFrame(client, carrier, baby, tickDelta, visualConfig);
            if (frame.suppressForLocalFirstPerson()) {
                continue;
            }
            EntityRenderState renderState = dispatcher.extractEntity(baby, tickDelta);
            applyVisualFrame(renderState, frame, cameraPosition);
            renderState.nameTag = null;
            renderState.scoreText = null;
            renderState.shadowRadius = 0.0F;
            renderState.shadowPieces.clear();
            renderState.setRenderData(NeoForgeCarriedBabyRenderState.SUPPRESS_VANILLA_RENDER, false);
            extractedStates.add(renderState);
        }
        return List.copyOf(extractedStates);
    }

    public static void submitCarriedBabies(SubmitCustomGeometryEvent event) {
        List<EntityRenderState> states = event.getLevelRenderState().getRenderData(CARRIED_BABIES);
        if (states == null || states.isEmpty()) {
            return;
        }

        var cameraState = event.getLevelRenderState().cameraRenderState;
        Vec3 cameraPosition = cameraState.pos;
        EntityRenderDispatcher dispatcher = Minecraft.getInstance().getEntityRenderDispatcher();
        for (EntityRenderState renderState : states) {
            dispatcher.submit(
                    renderState,
                    cameraState,
                    renderState.x - cameraPosition.x,
                    renderState.y - cameraPosition.y,
                    renderState.z - cameraPosition.z,
                    event.getPoseStack(),
                    event.getSubmitNodeCollector()
            );
        }
    }

    static void applyVisualFrame(EntityRenderState renderState, CarriedBabyVisualFrame frame, Vec3 cameraPosition) {
        Vec3 heldPosition = frame.position();
        renderState.x = heldPosition.x;
        renderState.y = heldPosition.y;
        renderState.z = heldPosition.z;
        renderState.distanceToCameraSq = cameraPosition.distanceToSqr(heldPosition);
        if (renderState instanceof LivingEntityRenderState livingRenderState) {
            livingRenderState.yRot += (float) frame.yawDegrees();
            livingRenderState.bodyRot += (float) frame.yawDegrees();
            if (!usesSleepyModelPose(renderState, frame.sleepyVisualPhase())) {
                livingRenderState.xRot += (float) frame.pitchDegrees();
            }
        }
        applySleepyModelPose(renderState, frame.sleepyVisualPhase());
    }

    private static boolean usesSleepyModelPose(
            EntityRenderState renderState,
            CarriedBabySleepyVisualPhase sleepyVisualPhase
    ) {
        return sleepyVisualPhase != CarriedBabySleepyVisualPhase.ALERT && renderState instanceof FelineRenderState;
    }

    private static void applySleepyModelPose(
            EntityRenderState renderState,
            CarriedBabySleepyVisualPhase sleepyVisualPhase
    ) {
        if (!(renderState instanceof FelineRenderState felineRenderState)) {
            return;
        }

        float lieDownAmount = switch (sleepyVisualPhase) {
            case ALERT -> 0.0F;
            case SLEEPY -> 0.45F;
            case ASLEEP -> 1.0F;
        };
        if (lieDownAmount <= 0.0F) {
            return;
        }

        felineRenderState.isSprinting = false;
        felineRenderState.isSitting = false;
        felineRenderState.lieDownAmount = Math.max(felineRenderState.lieDownAmount, lieDownAmount);
        felineRenderState.lieDownAmountTail = Math.max(felineRenderState.lieDownAmountTail, lieDownAmount);
        felineRenderState.relaxStateOneAmount = Math.max(felineRenderState.relaxStateOneAmount, lieDownAmount);
    }

    private static CarriedBabyVisualFrame visualFrame(
            Minecraft client,
            Entity carrier,
            Entity baby,
            float tickDelta,
            ClientCarryVisualConfig visualConfig
    ) {
        Vec3 base = carrier.getPosition(tickDelta);
        Vec3 forward = carrier.getViewVector(tickDelta);
        Vec3 horizontalForward = new Vec3(forward.x, 0.0D, forward.z);
        if (horizontalForward.lengthSqr() < 1.0E-5D) {
            horizontalForward = Vec3.directionFromRotation(0.0F, carrier.getViewYRot(tickDelta));
        }
        horizontalForward = horizontalForward.normalize();

        boolean leftMainArm = carrier instanceof LivingEntity living && living.getMainArm() == HumanoidArm.LEFT;
        CarriedBabySizeBucket sizeBucket = CarriedBabySizeClassifier.classify(
                EntityType.getKey(baby.getType()).toString(),
                baby.getBbHeight(),
                baby.getBbWidth()
        );
        boolean localFirstPerson = carrier == client.player && client.options.getCameraType().isFirstPerson();
        sizeBucket = effectiveSizeBucket(sizeBucket, localFirstPerson, visualConfig);
        CarriedBabyPlacement.PlacementResult placement = CarriedBabyPlacement.placement(
                base,
                horizontalForward,
                carrier.getBbHeight(),
                baby.getBbHeight(),
                baby.getBbWidth(),
                leftMainArm,
                baby.tickCount + tickDelta,
                sizeBucket,
                localFirstPerson,
                visualConfig.firstPersonLargeBabyVisibilityMode()
        );
        NeoForgeCarriedBabyRenderState.ensureLocalSleepyVisual(
                baby.getId(),
                baby.tickCount + LOCAL_SLEEPY_VISUAL_DELAY_TICKS,
                LOCAL_ASLEEP_VISUAL_DELAY_TICKS
        );
        CarriedBabySleepyVisualPhase sleepyVisualPhase = NeoForgeCarriedBabyRenderState.sleepyVisualPhaseFor(
                baby.getId(),
                baby.tickCount,
                visualConfig.sleepyCarryVisualsEnabled()
        );
        return NeoForgeCarriedBabyRenderState.localReactionFor(baby.getId())
                .filter(reactionState -> baby.tickCount - reactionState.startTick() < reactionState.durationTicks())
                .map(reactionState -> CarriedBabyVisualFrame.evaluate(
                        placement,
                        CarriedBabyReactionRegistry.reactionFor(
                                EntityType.getKey(baby.getType()).toString(),
                                visualConfig.carriedBabyReactionsEnabled(),
                                Set.copyOf(visualConfig.disabledCarriedReactionAnimals()),
                                visualConfig.animalReactionIntensity()
                        ),
                        reactionState.startTick(),
                        baby.tickCount,
                        sleepyVisualPhase,
                        true
                ))
                .orElseGet(() -> CarriedBabyVisualFrame.evaluate(
                        placement,
                        null,
                        0,
                        baby.tickCount,
                        sleepyVisualPhase,
                        true
                ));
    }

    static CarriedBabySizeBucket effectiveSizeBucket(
            CarriedBabySizeBucket classifiedSizeBucket,
            boolean localFirstPerson,
            ClientCarryVisualConfig visualConfig
    ) {
        if (localFirstPerson || visualConfig.largeBabyTuckedPoseEnabled()) {
            return classifiedSizeBucket;
        }
        return CarriedBabySizeBucket.MEDIUM;
    }
}
