package net.ucucraft.mobs.metric;

import org.bukkit.inventory.ItemStack;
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

    private static final org.bukkit.NamespacedKey CUSTOM_ITEM = new org.bukkit.NamespacedKey("ucucraftitems", "item_id");

    private record Metric(ToDoubleFunction<Player> raw, double weight, double scale) {
    }

    private final Map<String, ToDoubleFunction<Player>> providers = new LinkedHashMap<>();
    private final Map<String, Metric> metrics = new LinkedHashMap<>();

    private double overshoot = 1.5;
    private double points = 100.0;

    public MetricService(CountriesHook countries) {
        providers.put("era", player -> Math.max(0, countries.eraIndex(player.getUniqueId())));
        providers.put("gear", MetricService::gear);
        providers.put("playtime", player -> player.getStatistic(Statistic.PLAY_ONE_MINUTE) / 20.0 / 3600.0);
    }

    private static double gear(Player player) {
        var inv = player.getInventory();
        double armor = 0;
        for (var piece : inv.getArmorContents()) {
            if (piece == null) continue;
            String id = piece.getPersistentDataContainer().get(CUSTOM_ITEM, org.bukkit.persistence.PersistentDataType.STRING);
            armor += id != null && id.startsWith("rose_gold_") ? 3.5 : rank(piece.getType().name());
        }
        double weapon = Math.max(weaponRank(inv.getItemInMainHand()), weaponRank(inv.getItemInOffHand()));
        return weapon * 0.5 + armor / 8.0;
    }

    private static int weaponRank(ItemStack item) {
        String name = item.getType().name();
        if (name.equals("BOW") || name.equals("CROSSBOW")) return item.getEnchantments().isEmpty() ? 2 : 3;
        if (name.equals("TRIDENT") || name.equals("MACE")) return 4;
        if (!name.endsWith("_SWORD") && !name.endsWith("_AXE") && !name.endsWith("_SPEAR")) return 0;
        return rank(name);
    }

    private static int rank(String name) {
        int end = name.indexOf('_');
        return switch (end < 0 ? name : name.substring(0, end)) {
            case "NETHERITE" -> 5;
            case "DIAMOND" -> 4;
            case "IRON", "TURTLE" -> 3;
            case "COPPER", "CHAINMAIL", "STONE" -> 2;
            case "LEATHER", "WOODEN", "GOLDEN" -> 1;
            default -> 0;
        };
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
