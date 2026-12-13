package net.ucucraft.mobs.variant;

import com.destroystokyo.paper.entity.ai.VanillaGoal;
import com.google.gson.JsonObject;
import kr.toxicity.model.api.BetterModel;
import kr.toxicity.model.api.animation.AnimationIterator;
import kr.toxicity.model.api.animation.AnimationModifier;
import kr.toxicity.model.api.bukkit.platform.BukkitAdapter;
import kr.toxicity.model.api.tracker.*;
import net.ucucraft.mobs.variant.Roster.Variant;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Sound;
import org.bukkit.SoundCategory;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.*;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Function;

/**
 * Puts a full animated body over a hidden vanilla mob and drives its clips.
 * BetterModel starts idle and walk by itself. Everything else depends on what the mob is doing.
 */
final class Bodies implements Runnable {
    private static final int AIM = 10, SWIM = 15, HURT = 20, STRIKE = 30, SWELL = 40, DEATH = 100;
    /** Hide the vanilla body, held items and outline. Flames stay visible so players can see a mob burning. */
    private static final EntityHideOption HIDDEN = new EntityHideOption(true, false, true, true);
    private static final ModelRotator PITCHED = pitched();
    private final Map<UUID, Body> bodies = new HashMap<>();
    /** Players whose client reported the model pack. Everyone else keeps seeing the vanilla mob. */
    private final Set<UUID> equipped = ConcurrentHashMap.newKeySet();
    private volatile boolean packRequired;

    private static final class Body {
        final LivingEntity entity;
        final Variant variant;
        final EntityTracker tracker;
        Location last;
        boolean swelling;
        int dead;
        /** Ground covered by a ship underneath since the last look. */
        double rideX, rideZ;
        // Written on the server thread and read by BetterModel's animation thread.
        volatile float pace;
        volatile boolean moving, hostile, swimming;

        Body(LivingEntity entity, Variant variant, EntityTracker tracker) {
            this.entity = entity;
            this.variant = variant;
            this.tracker = tracker;
            last = entity.getLocation();
        }
    }

    Bodies(JavaPlugin plugin) {
        Bukkit.getScheduler().runTaskTimer(plugin, this, 2, 2);
    }

    private static ModelRotator pitched() {
        var json = new JsonObject();
        json.addProperty("name", "default");
        return ModelRotator.deserialize(json);
    }

    /** Living land mobs wearing a body within the given distance. */
    long near(Location at, double range) {
        return bodies.values().stream().filter(b -> !b.variant.sea() && !b.entity.isDead()
                && b.entity.getWorld() == at.getWorld() && b.entity.getLocation().distanceSquared(at) < range * range).count();
    }
    void packRequired(boolean value) { packRequired = value; }
    void equipped(UUID player, boolean loaded) {
        if (loaded) equipped.add(player); else equipped.remove(player);
    }

    /** Resend nearby variants once a late pack download finishes. */
    void refresh(JavaPlugin plugin, Player player) {
        for (Body body : bodies.values()) {
            if (!body.entity.isValid() || !player.canSee(body.entity) || body.entity.getWorld() != player.getWorld()
                    || body.entity.getLocation().distanceSquared(player.getLocation()) > 128 * 128) continue;
            player.hideEntity(plugin, body.entity);
            player.showEntity(plugin, body.entity);
        }
    }

    boolean dress(LivingEntity entity, Variant v) {
        var renderer = BetterModel.modelOrNull(v.model());
        if (renderer == null || !entity.getType().name().equals(v.species())) return false;
        var tracker = renderer.getOrCreate(BukkitAdapter.adapt(entity), TrackerModifier.DEFAULT, created -> {
            created.hideOption(HIDDEN);
            created.spawnCondition(p -> !packRequired || equipped.contains(p.uuid()));
        });
        tracker.hideOption(HIDDEN);
        SeaLife life = v.sea() ? SeaLife.of(v.slug()) : null;
        if (life != null) {
            // The vanilla animal only supplies a hitbox. The model keeps its own size.
            attribute(entity, Attribute.SCALE, life.hitbox);
            tracker.scaler(ModelScaler.value(life.size));
            tracker.rotator(PITCHED);
        } else if (entity instanceof Spider) {
            // Clients draw spider eyes even on a hidden spider. Shrink it so they stay inside the new head.
            attribute(entity, Attribute.SCALE, .86);
            tracker.scaler(ModelScaler.value(1));
        } else if (entity instanceof Silverfish crab) {
            // Crabs are too flat to cover a spider's eyes. A large silverfish has none, but must not burrow into stone.
            attribute(entity, Attribute.SCALE, 2.4);
            tracker.scaler(ModelScaler.value(1));
            Bukkit.getMobGoals().removeGoal(crab, VanillaGoal.SILVERFISH_MERGE_WITH_STONE);
            Bukkit.getMobGoals().removeGoal(crab, VanillaGoal.SILVERFISH_WAKE_UP_FRIENDS);
            entity.setSilent(true);
        }
        if (v.slug().equals("captain_blacktide")) attribute(entity, Attribute.SCALE, 1.16);
        if (v.elemental()) {
            attribute(entity, Attribute.STEP_HEIGHT, 1.1);
            attribute(entity, Attribute.SAFE_FALL_DISTANCE, 64);
            entity.setSilent(true);
        }
        var body = new Body(entity, v, tracker);
        bodies.put(entity.getUniqueId(), body);
        // Match the stride to real ground speed. Sea life has no navigator for the built-in check to read.
        tracker.replace("walk", "walk", AnimationModifier.builder().start(4).end(4).type(AnimationIterator.Type.LOOP)
                .predicate(() -> body.moving).speed(() -> body.pace).build());
        tracker.animate("aggro", AnimationModifier.builder().start(5).end(5).priority(AIM)
                .type(AnimationIterator.Type.LOOP).predicate(() -> body.hostile).build());
        tracker.animate("swim", AnimationModifier.builder().start(6).end(6).priority(SWIM)
                .type(AnimationIterator.Type.LOOP).predicate(() -> body.swimming).build());
        return true;
    }

    private static void attribute(LivingEntity entity, Attribute key, double value) {
        var found = entity.getAttribute(key);
        if (found == null) {
            entity.registerAttribute(key);
            found = entity.getAttribute(key);
        }
        if (found != null) found.setBaseValue(value);
    }

    @Override
    public void run() {
        for (var all = bodies.values().iterator(); all.hasNext();) {
            Body body = all.next();
            LivingEntity entity = body.entity;
            if (!entity.isValid() || body.tracker.isClosed()) {
                // The renderer closes a dead model when its clip ends. Never leave one standing if that fails.
                boolean over = entity.isDead() && ++body.dead > 15;
                if (over) body.tracker.close();
                if (over || !entity.isDead() || body.tracker.isClosed()) all.remove();
                continue;
            }
            body.dead = 0;
            Location now = entity.getLocation();
            double step = now.getWorld() == body.last.getWorld()
                    ? Math.hypot(now.getX() - body.last.getX() - body.rideX, now.getZ() - body.last.getZ() - body.rideZ) / 2 : 0;
            body.last = now;
            body.rideX = body.rideZ = 0;
            boolean sea = body.variant.sea();
            // The clips were drawn for a zombie's 0.1 blocks per tick. Large swimmers stroke more slowly.
            body.pace = (float) Math.clamp(step / (sea ? .22 : .1), .45, 1.9);
            body.moving = step > (sea ? .06 : .012);
            if (entity instanceof Mob mob) body.hostile = mob.isAggressive() || (sea && mob.getTarget() != null);
            body.swimming = entity instanceof Drowned && entity.isInWater() && !entity.isOnGround();
            if (entity instanceof Creeper creeper) {
                boolean lit = creeper.getFuseTicks() > 0 || creeper.isIgnited();
                if (lit && !body.swelling) play(body, "swell", 2, SWELL, 1, true);
                if (!lit && body.swelling) body.tracker.stopAnimation("swell");
                body.swelling = lit;
            }
            if (body.variant.elemental() && Math.random() < .012) voice(entity, body.variant, "idle");
            if (entity instanceof Cow && !body.moving && Math.random() < .006) play(body, "graze", 6, AIM, 1, false);
        }
    }

    void play(Entity entity, String clip) { play(entity, clip, 1, STRIKE, 1); }

    /** Loop a clip over the stride until it is switched off. */
    void hold(LivingEntity entity, String clip, boolean on) {
        var body = bodies.get(entity.getUniqueId());
        if (body == null) return;
        body.tracker.stopAnimation(clip);
        if (on && body.dead == 0) body.tracker.animate(clip, AnimationModifier.builder().start(2).end(3).priority(SWELL)
                .type(AnimationIterator.Type.LOOP).build());
    }

    void carried(LivingEntity entity, double dx, double dz) {
        var body = bodies.get(entity.getUniqueId());
        if (body == null) return;
        body.rideX += dx;
        body.rideZ += dz;
    }

    void strike(Entity entity) { play(entity, "attack", 1, STRIKE, 1); }
    void shoot(Entity entity) { play(entity, "shoot", 1, STRIKE, 1); }
    void hurt(LivingEntity entity) {
        play(entity, "hurt", 1, HURT, 1);
        var body = bodies.get(entity.getUniqueId());
        if (body != null && body.variant.elemental()) voice(entity, body.variant, "hurt");
    }
    /**
     * BetterModel plays the death clip itself at the lowest priority and removes the model when it ends.
     * Anything still layered above would hide the clip and leave a statue, so clear the way first.
     */
    void death(LivingEntity entity) {
        var body = bodies.get(entity.getUniqueId());
        if (body == null) return;
        body.dead = 1;
        body.hostile = body.moving = body.swimming = false;
        for (String clip : List.of("aggro", "swim", "attack", "shoot", "hurt", "swell", "graze", "leap")) body.tracker.stopAnimation(clip);
        if (body.variant.elemental()) voice(entity, body.variant, "death");
    }

    /** Operator preview of one clip, or null when the model has no such clip. */
    boolean preview(LivingEntity entity, String clip) {
        var body = bodies.get(entity.getUniqueId());
        return body != null && body.tracker.animate(clip, AnimationModifier.builder().start(2).end(4).priority(DEATH)
                .type(AnimationIterator.Type.PLAY_ONCE).build());
    }

    private void play(Entity entity, String clip, int start, int priority, float speed) {
        var body = bodies.get(entity.getUniqueId());
        if (body != null) play(body, clip, start, priority, speed, false);
    }

    private static void play(Body body, String clip, int start, int priority, float speed, boolean hold) {
        if (body.dead > 0) return;
        // A repeated hit restarts the clip.
        body.tracker.stopAnimation(clip);
        body.tracker.animate(clip, AnimationModifier.builder().start(start).end(hold ? 0 : 4).priority(priority).speed(speed)
                .type(hold ? AnimationIterator.Type.HOLD_ON_LAST : AnimationIterator.Type.PLAY_ONCE).build());
    }

    private static void voice(LivingEntity entity, Variant v, String kind) {
        Function<Sound[], Sound> choose = all -> kind.equals("hurt") ? all[1] : kind.equals("death") ? all[2] : all[0];
        Sound sound = choose.apply(v.trait().equals("ember")
                ? new Sound[]{Sound.ENTITY_BLAZE_AMBIENT, Sound.ENTITY_BLAZE_HURT, Sound.ENTITY_BLAZE_DEATH}
                : new Sound[]{Sound.ENTITY_BREEZE_IDLE_GROUND, Sound.ENTITY_BREEZE_HURT, Sound.ENTITY_BREEZE_DEATH});
        entity.getWorld().playSound(entity.getLocation(), sound, SoundCategory.HOSTILE, .8f, .85f + (float) Math.random() * .3f);
    }
}
