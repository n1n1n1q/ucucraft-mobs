package net.ucucraft.mobs.variant;

import net.ucucraft.mobs.mob.MobTags;
import net.kyori.adventure.text.Component;
import org.bukkit.event.entity.EntityDeathEvent;
import io.papermc.paper.event.player.PlayerTrackEntityEvent;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.EntityType;
import org.bukkit.entity.Mob;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.CreatureSpawnEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.random.RandomGenerator;

public final class RegionalVariants implements Listener {
    private record Habitat(String biome, EntityType species) {}
    private final Map<Habitat, List<String>> pools = new HashMap<>();
    private final Map<String, Material> icons = new HashMap<>();
    private record Find(Material supply, Material template, String customPattern, String profession) {}
    private final Map<String, Find> finds = new HashMap<>();
    private final MobTags tags;
    private final JavaPlugin plugin;
    private final NamespacedKey identity;
    private final RandomGenerator random;

    public RegionalVariants(JavaPlugin plugin, RandomGenerator random, MobTags tags) {
        this.tags = tags;
        this.plugin = plugin;
        this.random = random;
        identity = new NamespacedKey(plugin, "regional_variant");
    }

    public void reload() {
        File file = new File(plugin.getDataFolder(), "variants.yml");
        if (!file.exists()) plugin.saveResource("variants.yml", false);
        var yaml = YamlConfiguration.loadConfiguration(file);
        pools.clear();
        icons.clear();
        finds.clear();
        for (String region : yaml.getKeys(false)) {
            try {
                String custom = yaml.getString(region + ".custom-pattern");
                Material template = custom == null
                        ? Material.valueOf(yaml.getString(region + ".trim") + "_ARMOR_TRIM_SMITHING_TEMPLATE") : Material.PAPER;
                var find = new Find(Material.valueOf(yaml.getString(region + ".supply")), template, custom,
                        yaml.getString(region + ".profession"));
                if (custom != null && custom.isBlank()) throw new IllegalArgumentException("empty custom-pattern");
                if (find.profession() == null || find.profession().isBlank()) throw new IllegalArgumentException("missing profession");
                for (var entry : yaml.getList(region + ".variants", List.of())) {
                    List<?> row = (List<?>) entry;
                    String id = row.get(0).toString().toLowerCase(Locale.ROOT).replace(' ', '_');
                    EntityType species = EntityType.valueOf(row.get(1).toString());
                    finds.put(id, find);
                    icons.put(id, Material.valueOf(row.get(2).toString()));
                    for (String biome : yaml.getStringList(region + ".biomes")) {
                        pools.computeIfAbsent(new Habitat("minecraft:" + biome, species), k -> new ArrayList<>()).add(id);
                    }
                }
            } catch (RuntimeException invalid) {
                plugin.getLogger().warning("Invalid mob habitat " + region + " in variants.yml: " + invalid.getMessage());
            }
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onSpawn(CreatureSpawnEvent event) {
        if (event.getSpawnReason() != CreatureSpawnEvent.SpawnReason.NATURAL || !(event.getEntity() instanceof Mob mob)) return;
        var options = pools.get(new Habitat(mob.getLocation().getBlock().getBiome().getKey().toString(), mob.getType()));
        if (options == null || random.nextDouble() >= plugin.getConfig().getDouble("regional-variant-chance", 0.18)) return;
        mob.getPersistentDataContainer().set(identity, PersistentDataType.STRING, options.get(random.nextInt(options.size())));
    }

    @EventHandler(ignoreCancelled = true)
    public void onDeath(EntityDeathEvent event) {
        var entity = event.getEntity();
        if (entity.getKiller() == null || tags.origin(entity) != MobTags.Origin.NATURAL) return;
        var find = finds.get(entity.getPersistentDataContainer().get(identity, PersistentDataType.STRING));
        if (find == null) return;
        double multiplier = 1.0 + Math.clamp(tags.difficulty(entity), 0, 100) / 100.0;
        double roll = random.nextDouble() / multiplier;
        var config = plugin.getConfig();
        double scroll = config.getDouble("regional-finds.scroll-chance", 0.008);
        double template = config.getDouble("regional-finds.template-chance", 0.035);
        if (roll < scroll) {
            var item = new ItemStack(Material.PAPER);
            item.editMeta(meta -> {
                String profession = find.profession();
                meta.displayName(Component.text(
                        Character.toUpperCase(profession.charAt(0)) + profession.substring(1) + " Scroll"));
                meta.setEnchantmentGlintOverride(true);
                meta.getPersistentDataContainer().set(new NamespacedKey("ucucraftskills", "scroll_class"),
                        PersistentDataType.STRING, profession);
            });
            event.getDrops().add(item);
        } else if (roll < scroll + template) {
            var item = new ItemStack(find.template());
            if (find.customPattern() != null) {
                item.editMeta(meta -> {
                    String id = find.customPattern();
                    meta.displayName(Component.text(Character.toUpperCase(id.charAt(0)) + id.substring(1) + " Template"));
                    meta.setEnchantmentGlintOverride(true);
                    meta.getPersistentDataContainer().set(new NamespacedKey("ucucraftskills", "trim_pattern"),
                            PersistentDataType.STRING, id);
                });
            }
            event.getDrops().add(item);
        } else if (roll < scroll + template + config.getDouble("regional-finds.supply-chance", 0.12)) {
            event.getDrops().add(new ItemStack(find.supply(), random.nextInt(1, 4)));
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onTrack(PlayerTrackEntityEvent event) {
        if (!(event.getEntity() instanceof Mob mob)) return;
        String id = mob.getPersistentDataContainer().get(identity, PersistentDataType.STRING);
        Material icon = icons.get(id);
        if (icon == null) return;
        var viewer = event.getPlayer();
        // Send after the initial spawn/equipment packets. Never touch the server-side equipment.
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            if (!mob.isValid() || !mob.getTrackedBy().contains(viewer)) return;
            var equipment = mob.getEquipment();
            var helmet = equipment == null ? null : equipment.getHelmet();
            if (helmet == null || helmet.getType().isAir()) {
                viewer.sendEquipmentChange(mob, EquipmentSlot.HEAD, new ItemStack(icon));
            }
        });
    }
}
