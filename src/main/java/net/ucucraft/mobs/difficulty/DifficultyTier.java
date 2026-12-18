package net.ucucraft.mobs.difficulty;

import java.util.List;

import org.bukkit.configuration.ConfigurationSection;

/**
 * One difficulty band. {@code threshold} is the minimum local difficulty at which the tier applies;
 * the multipliers scale spawned mobs and {@code extraMobs} are additional BetterMob types that may
 * spawn alongside them once this tier is reached.
 */
public record DifficultyTier(
        String id,
        double threshold,
        double healthMultiplier,
        double damageMultiplier,
        double speedMultiplier,
        List<String> extraMobs,
        double extraChance,
        int extraCount) {

    public static DifficultyTier from(String id, ConfigurationSection section) {
        return new DifficultyTier(
                id,
                section.getDouble("threshold", 0.0),
                section.getDouble("health-multiplier", 1.0),
                section.getDouble("damage-multiplier", 1.0),
                section.getDouble("speed-multiplier", 1.0),
                section.getStringList("extra-mobs"),
                section.getDouble("extra-chance", 0.0),
                section.getInt("extra-count", 0));
    }
}
