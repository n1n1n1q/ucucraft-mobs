package net.ucucraft.mobs.difficulty;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;

import net.ucucraft.mobs.metric.MetricService;
import org.bukkit.Location;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Player;

/**
 * Localised difficulty: how strong mobs should be at a given location, derived from the metric
 * scores of the players nearby. Higher mean era / playtime around a spot raises its difficulty,
 * so danger tracks each region's own players rather than a single server-wide number.
 */
public final class DifficultyService {

    private enum Aggregation { MEAN, MAX }

    private final MetricService metrics;
    private final List<DifficultyTier> tiers = new ArrayList<>();

    private double influenceRadius = 80.0;
    private double baseline = 0.0;
    private double ignoreGap = 60.0;
    private Aggregation aggregation = Aggregation.MEAN;

    public DifficultyService(MetricService metrics) {
        this.metrics = metrics;
    }

    public void reload(ConfigurationSection section) {
        influenceRadius = section.getDouble("influence-radius", 80.0);
        baseline = section.getDouble("baseline", 0.0);
        ignoreGap = section.getDouble("ignore-gap", 60.0);
        aggregation = "max".equalsIgnoreCase(section.getString("aggregation", "mean"))
                ? Aggregation.MAX : Aggregation.MEAN;

        tiers.clear();
        ConfigurationSection tierSection = section.getConfigurationSection("tiers");
        if (tierSection != null) {
            for (String id : tierSection.getKeys(false)) {
                ConfigurationSection tier = tierSection.getConfigurationSection(id);
                if (tier != null) {
                    tiers.add(DifficultyTier.from(id.toLowerCase(Locale.ROOT), tier));
                }
            }
        }
        tiers.sort(Comparator.comparingDouble(DifficultyTier::threshold).reversed());
    }

    public double playerScore(Player player) {
        return metrics.score(player);
    }

    /** Aggregated difficulty from players within the influence radius of {@code location}. */
    public double localDifficulty(Location location) {
        if (location.getWorld() == null) {
            return baseline;
        }
        double radiusSq = influenceRadius * influenceRadius;
        double sum = 0.0;
        double max = 0.0;
        int count = 0;
        for (Player player : location.getWorld().getPlayers()) {
            if (player.getLocation().distanceSquared(location) > radiusSq) {
                continue;
            }
            double score = metrics.score(player);
            sum += score;
            max = Math.max(max, score);
            count++;
        }
        if (count == 0) {
            return baseline;
        }
        return aggregation == Aggregation.MAX ? max : sum / count;
    }

    public DifficultyTier tierFor(double difficulty) {
        for (DifficultyTier tier : tiers) {
            if (difficulty >= tier.threshold()) {
                return tier;
            }
        }
        return tiers.isEmpty() ? null : tiers.get(tiers.size() - 1);
    }

    public DifficultyTier tierAt(Location location) {
        return tierFor(localDifficulty(location));
    }

    /**
     * Whether mobs should ignore this player at the given difficulty: true when the player's own
     * score trails the local difficulty by more than the configured gap.
     */
    public boolean shouldIgnore(Player player, double localDifficulty) {
        return ignoreGap > 0 && (localDifficulty - metrics.score(player)) > ignoreGap;
    }
}
