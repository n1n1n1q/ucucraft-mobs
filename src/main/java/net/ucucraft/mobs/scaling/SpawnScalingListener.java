package net.ucucraft.mobs.scaling;

import org.bukkit.entity.Enemy;
import org.bukkit.event.entity.CreatureSpawnEvent;
import java.util.List;
import java.util.random.RandomGenerator;

import io.lumine.mythic.bukkit.events.MythicMobSpawnEvent;
import net.ucucraft.mobs.difficulty.DifficultyService;
import net.ucucraft.mobs.difficulty.DifficultyTier;
import net.ucucraft.mobs.hook.MythicHook;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.mob.MobTags.Origin;
import org.bukkit.Location;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.LivingEntity;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

/**
 * Scales every MythicMob to its local difficulty on spawn and, at higher tiers, seeds extra mobs
 * around it. Extra mobs are tagged {@link Origin#EXTRA} so they never cascade further.
 */
public final class SpawnScalingListener implements Listener {

    private final DifficultyService difficulty;
    private final ScalingService scaling;
    private final MythicHook mythic;
    private final MobTags tags;
    private final SpawnGuard guard;
    private final RandomGenerator random;

    private boolean enabled = true;
    private double extraRadius = 4.0;

    public SpawnScalingListener(DifficultyService difficulty, ScalingService scaling, MythicHook mythic,
                                MobTags tags, SpawnGuard guard, RandomGenerator random) {
        this.difficulty = difficulty;
        this.scaling = scaling;
        this.mythic = mythic;
        this.tags = tags;
        this.guard = guard;
        this.random = random;
    }

    public void reload(ConfigurationSection section) {
        enabled = section.getBoolean("enabled", true);
        extraRadius = section.getDouble("extra-radius", 4.0);
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onSpawn(MythicMobSpawnEvent event) {
        Origin expected = guard.consume();
        if (!enabled || !(event.getEntity() instanceof LivingEntity entity)) {
            return;
        }
        Origin origin = expected != null ? expected : Origin.NATURAL;
        tags.setOrigin(entity, origin);

        Location location = event.getLocation();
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
                || !(mob instanceof Enemy) || mythic.isMythicMob(mob) || tags.difficulty(mob) >= 0) return;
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
            guard.expect(Origin.EXTRA);
            mythic.spawn(type, scatter(location), 1);
            guard.consume();
        }
    }

    private Location scatter(Location center) {
        double dx = (random.nextDouble() * 2 - 1) * extraRadius;
        double dz = (random.nextDouble() * 2 - 1) * extraRadius;
        return center.clone().add(dx, 0, dz);
    }
}
