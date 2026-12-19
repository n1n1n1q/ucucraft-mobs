package net.ucucraft.mobs.variant;

import java.util.List;
import java.util.Locale;
import java.util.random.RandomGenerator;

import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Mob;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;

import net.ucucraft.mobs.variant.Roster.Variant;

/**
 * The time of year in the spawn roll. Weather's calendar names the season; each season has a pool
 * of its own kinds in the roster, kept to the places where that season is felt (no snowmen in a
 * tropical winter), and ordinary mobs may come wearing something for the season.
 */
final class Seasons {
    private final JavaPlugin plugin;
    private final RandomGenerator random;

    Seasons(JavaPlugin plugin, RandomGenerator random) {
        this.plugin = plugin;
        this.random = random;
    }

    private ConfigurationSection config() {
        return plugin.getConfig().getConfigurationSection("seasons");
    }

    boolean enabled() {
        var c = config();
        return c != null && c.getBoolean("enabled", true);
    }

    /** The season's kinds for this species here, or empty when the roll is not for the season. */
    List<Variant> pool(Roster roster, Location at, String type) {
        var c = config();
        if (!enabled()) return List.of();
        String season = WorldHooks.season(at.getWorld());
        if (season == null) return List.of();
        var options = roster.season(season, type);
        if (options.isEmpty() || !felt(c.getConfigurationSection("pools." + season), at)) return List.of();
        return random.nextDouble() < c.getDouble("variant-chance", .12) ? options : List.of();
    }

    /** The season whose kinds belong here now, or null: none, out of its temperature band or turned off. */
    String here(Location at) {
        if (!enabled()) return null;
        String season = WorldHooks.season(at.getWorld());
        if (season == null) return null;
        var c = config();
        return felt(c == null ? null : c.getConfigurationSection("pools." + season), at) ? season : null;
    }

    /** Within the season's temperature band, when it has one. */
    private static boolean felt(ConfigurationSection band, Location at) {
        if (band == null) return true;
        double t = WorldHooks.temperature(at);
        if (Double.isNaN(t)) return true;
        return t >= band.getDouble("min-temperature", Double.NEGATIVE_INFINITY)
                && t <= band.getDouble("max-temperature", Double.POSITIVE_INFINITY);
    }

    /** Put the season's headwear on an ordinary mob: a carved pumpkin in autumn, a holiday hat in winter. */
    boolean headwear(Mob mob) {
        var c = config();
        if (!enabled() || c == null) return false;
        String season = WorldHooks.season(mob.getWorld());
        var hat = season == null ? null : c.getConfigurationSection("headwear." + season);
        if (hat == null || random.nextDouble() >= hat.getDouble("chance", 0)) return false;
        List<String> types = hat.getStringList("types");
        if (!types.isEmpty() && !types.contains(mob.getType().name())) return false;
        var gear = mob.getEquipment();
        if (gear == null || !gear.getHelmet().isEmpty()) return false;
        ItemStack item = item(hat.getString("item", ""));
        if (item == null) return false;
        gear.setHelmet(item);
        gear.setHelmetDropChance((float) hat.getDouble("drop-chance", 0));
        return true;
    }

    /** A vanilla material, or a UCUCraft Items id. */
    private static ItemStack item(String id) {
        var material = Material.matchMaterial(id.toUpperCase(Locale.ROOT));
        if (material != null && material.isItem()) return new ItemStack(material);
        return WorldHooks.item(id);
    }
}
