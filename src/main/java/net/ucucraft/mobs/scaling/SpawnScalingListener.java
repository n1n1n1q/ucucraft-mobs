package net.ucucraft.mobs.scaling;

import org.bukkit.entity.Enemy;
import org.bukkit.event.entity.CreatureSpawnEvent;
import java.util.List;
import java.util.random.RandomGenerator;

import eu.northsoft.bettermob.api.event.mob.BetterMobSpawnEvent;
import net.ucucraft.mobs.difficulty.DifficultyService;
import net.ucucraft.mobs.difficulty.DifficultyTier;
import eu.northsoft.bettermob.api.BetterMobAPI;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.mob.MobTags.Origin;
import org.bukkit.Location;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.LivingEntity;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

/**
 * Scales every BetterMob to its local difficulty on spawn and, at higher tiers, seeds extra mobs
 * around it. Extra mobs are tagged {@link Origin#EXTRA} so they never cascade further.
 */
public final class SpawnScalingListener implements Listener {

    private final DifficultyService difficulty;
    private final ScalingService scaling;
    private final BetterMobAPI engine;
    private final MobTags tags;
    private final SpawnGuard guard;
    private final RandomGenerator random;

    private boolean enabled = true;
    private double extraRadius = 4.0;

    public SpawnScalingListener(DifficultyService difficulty, ScalingService scaling, BetterMobAPI engine,
                                MobTags tags, SpawnGuard guard, RandomGenerator random) {
        this.difficulty = difficulty;
        this.scaling = scaling;
        this.engine = engine;
        this.tags = tags;
        this.guard = guard;
        this.random = random;
    }

    public void reload(ConfigurationSection section) {
        enabled = section.getBoolean("enabled", true);
        extraRadius = section.getDouble("extra-radius", 4.0);
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onSpawn(BetterMobSpawnEvent event) {
        Origin expected = guard.consume(event.getMob().id());
        LivingEntity entity = event.getEntity();
        Origin origin = expected != null ? expected : Origin.NATURAL;
        tags.setOrigin(entity, origin);
        if (!enabled || !(entity instanceof Enemy)) return;

        Location location = entity.getLocation();
        double local = difficulty.localDifficulty(location);
        DifficultyTier tier = difficulty.tierFor(local);
        if (tier == null) {
            return;
        }
        if (tags.difficulty(entity) < 0) scaling.apply(entity, tier, local);

        if (origin == Origin.NATURAL) {
            rollExtras(location, tier);
        }
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onNaturalSpawn(CreatureSpawnEvent event) {
        var mob = event.getEntity();
        if (!enabled || event.getSpawnReason() != CreatureSpawnEvent.SpawnReason.NATURAL
                || !(mob instanceof Enemy) || engine.isBetterMob(mob) || tags.difficulty(mob) >= 0) return;
        double local = difficulty.localDifficulty(mob.getLocation());
        var tier = difficulty.tierFor(local);
        if (tier != null) scaling.apply(mob, tier, local);
    }

    private void rollExtras(Location location, DifficultyTier tier) {
        List<String> pool = tier.extraMobs();
        if (pool.isEmpty() || tier.extraChance() <= 0 || random.nextDouble() >= tier.extraChance()) {
            return;
        }
        for (int i = 0; i < tier.extraCount(); i++) {
            String type = pool.get(random.nextInt(pool.size()));
            guard.spawn(engine, type, scatter(location), Origin.EXTRA);
        }
    }

    private Location scatter(Location center) {
        double dx = (random.nextDouble() * 2 - 1) * extraRadius;
        double dz = (random.nextDouble() * 2 - 1) * extraRadius;
        return center.clone().add(dx, 0, dz);
    }
}
