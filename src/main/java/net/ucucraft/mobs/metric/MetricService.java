package net.ucucraft.mobs.metric;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.function.ToDoubleFunction;

import net.ucucraft.mobs.hook.CountriesHook;
import org.bukkit.Statistic;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Player;

/**
 * Turns a player into a single difficulty "power" score by combining weighted, normalised metrics.
 *
 * <p>Each metric contributes {@code weight * min(raw / scale, overshoot)}; the sum is multiplied by
 * {@code points} so tier thresholds read as round numbers. Raw providers live in {@link #providers},
 * so adding a new metric is one map entry plus a config block.
 */
public final class MetricService {

    private record Metric(ToDoubleFunction<Player> raw, double weight, double scale) {
    }

    private final Map<String, ToDoubleFunction<Player>> providers = new LinkedHashMap<>();
    private final Map<String, Metric> metrics = new LinkedHashMap<>();

    private double overshoot = 1.5;
    private double points = 100.0;

    public MetricService(CountriesHook countries) {
        providers.put("era", player -> Math.max(0, countries.eraIndex(player.getUniqueId())));
        providers.put("playtime", player -> player.getStatistic(Statistic.PLAY_ONE_MINUTE) / 20.0 / 3600.0);
    }

    public void reload(ConfigurationSection section) {
        metrics.clear();
        overshoot = section.getDouble("overshoot", 1.5);
        points = section.getDouble("points", 100.0);

        ConfigurationSection metricsSection = section.getConfigurationSection("metrics");
        if (metricsSection == null) {
            return;
        }
        for (String key : metricsSection.getKeys(false)) {
            ToDoubleFunction<Player> provider = providers.get(key);
            ConfigurationSection metric = metricsSection.getConfigurationSection(key);
            if (provider == null || metric == null || !metric.getBoolean("enabled", true)) {
                continue;
            }
            double scale = Math.max(1.0E-6, metric.getDouble("scale", 1.0));
            metrics.put(key, new Metric(provider, metric.getDouble("weight", 1.0), scale));
        }
    }

    /** Combined difficulty score of a single player, in difficulty points. */
    public double score(Player player) {
        double total = 0.0;
        for (Metric metric : metrics.values()) {
            double normalised = Math.min(metric.raw.applyAsDouble(player) / metric.scale, overshoot);
            total += metric.weight * normalised;
        }
        return total * points;
    }
}
