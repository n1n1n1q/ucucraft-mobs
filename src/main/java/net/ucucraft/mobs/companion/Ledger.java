package net.ucucraft.mobs.companion;

import org.bukkit.Location;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.io.IOException;
import java.util.*;

/** Who owns what and where it was last seen, so that a horn can call an animal whose chunk is asleep. */
final class Ledger {
    record Entry(UUID animal, UUID owner, String steed, String world, int x, int y, int z, long ridden) {}

    private final Map<UUID, Entry> entries = new LinkedHashMap<>();
    private final JavaPlugin plugin;
    private final File file;
    private boolean dirty;

    Ledger(JavaPlugin plugin) {
        this.plugin = plugin;
        file = new File(plugin.getDataFolder(), "companions.yml");
        var yaml = YamlConfiguration.loadConfiguration(file);
        for (String key : yaml.getKeys(false)) {
            try {
                var row = Objects.requireNonNull(yaml.getConfigurationSection(key));
                var id = UUID.fromString(key);
                entries.put(id, new Entry(id, UUID.fromString(Objects.requireNonNull(row.getString("owner"))), row.getString("steed"), row.getString("world"),
                        row.getInt("x"), row.getInt("y"), row.getInt("z"), row.getLong("ridden")));
            } catch (RuntimeException broken) {
                plugin.getLogger().warning("Skipped an unreadable line in companions.yml: " + key);
            }
        }
    }

    void note(Mount mount, boolean riding) {
        Location at = mount.animal.getLocation();
        var old = entries.get(mount.animal.getUniqueId());
        var next = new Entry(mount.animal.getUniqueId(), mount.owner, mount.steed.slug(), at.getWorld().getName(), at.getBlockX(), at.getBlockY(), at.getBlockZ(),
                riding ? System.currentTimeMillis() : old == null ? 0 : old.ridden());
        dirty |= !next.equals(entries.put(next.animal(), next));
    }

    void strike(UUID animal) { dirty |= entries.remove(animal) != null; }

    /** The one ridden last comes first. */
    List<Entry> of(UUID owner) {
        return entries.values().stream().filter(e -> e.owner().equals(owner)).sorted(Comparator.comparingLong(Entry::ridden).reversed()).toList();
    }

    void save() {
        if (!dirty) return;
        dirty = false;
        var yaml = new YamlConfiguration();
        for (Entry e : entries.values()) {
            String key = e.animal() + ".";
            yaml.set(key + "owner", e.owner().toString());
            yaml.set(key + "steed", e.steed());
            yaml.set(key + "world", e.world());
            yaml.set(key + "x", e.x());
            yaml.set(key + "y", e.y());
            yaml.set(key + "z", e.z());
            yaml.set(key + "ridden", e.ridden());
        }
        try {
            yaml.save(file);
        } catch (IOException e) {
            plugin.getLogger().warning("Could not save companions.yml: " + e.getMessage());
            dirty = true;
        }
    }
}
