package net.ucucraft.mobs.variant;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.random.RandomGenerator;

import org.bukkit.Bukkit;
import org.bukkit.GameMode;
import org.bukkit.HeightMap;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Tag;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Ageable;
import org.bukkit.entity.Animals;
import org.bukkit.entity.Entity;
import org.bukkit.entity.EntityType;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.CreatureSpawnEvent;
import org.bukkit.event.entity.CreatureSpawnEvent.SpawnReason;
import org.bukkit.plugin.java.JavaPlugin;

/**
 * Animals follow the year. Every interval each player outdoors in daylight may see a small group of
 * the season's animals arrive at the edge of sight, where the biome suits them; out of season some
 * kinds turn up less often. Arrivals are natural spawns, so Fauna still gives them their land's coat.
 */
final class SeasonAnimals implements Listener {
    record Entry(EntityType type, int weight, int min, int max, List<String> biomes, double minTemp, double maxTemp,
                 double babies, String ground) {}

    private final JavaPlugin plugin;
    private final RandomGenerator random;
    private final Seasons seasons;

    SeasonAnimals(JavaPlugin plugin, RandomGenerator random, Seasons seasons) {
        this.plugin = plugin;
        this.random = random;
        this.seasons = seasons;
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this::tick, 200, 20);
    }

    private long ticks;

    private ConfigurationSection config() {
        return plugin.getConfig().getConfigurationSection("seasons.animals");
    }

    private void tick() {
        var c = config();
        if (!seasons.enabled() || c == null || !c.getBoolean("enabled", true)) return;
        if (++ticks % Math.max(1, c.getInt("interval-seconds", 30)) != 0) return;
        for (Player player : Bukkit.getOnlinePlayers()) {
            if (player.getGameMode() == GameMode.SPECTATOR || player.getWorld().getEnvironment() != World.Environment.NORMAL) continue;
            if (random.nextDouble() >= c.getDouble("chance", .2)) continue;
            String season = WorldHooks.season(player.getWorld());
            if (season == null) continue;
            if (c.getBoolean("daylight-only", true) && !player.getWorld().isDayTime()) continue;
            arrive(player, season, c);
        }
    }

    private void arrive(Player player, String season, ConfigurationSection c) {
        List<Entry> entries = entries(c.getMapList(season));
        if (entries.isEmpty()) return;
        List<Double> range = c.getDoubleList("distance");
        double near = range.size() > 0 ? range.get(0) : 24, far = range.size() > 1 ? range.get(1) : 48;
        double angle = random.nextDouble() * Math.PI * 2, distance = near + random.nextDouble() * (far - near);
        Location base = player.getLocation();
        int x = (int) Math.floor(base.getX() + Math.cos(angle) * distance), z = (int) Math.floor(base.getZ() + Math.sin(angle) * distance);
        World world = player.getWorld();
        if (!world.isChunkLoaded(x >> 4, z >> 4)) return;
        Block ground = world.getHighestBlockAt(x, z, HeightMap.MOTION_BLOCKING_NO_LEAVES);
        Location at = ground.getLocation().add(.5, 1, .5);
        if (Math.abs(at.getY() - base.getY()) > 24 || !at.getBlock().isPassable() || !at.clone().add(0, 1, 0).getBlock().isPassable()) return;
        String biome = at.getBlock().getBiome().getKey().getKey();
        double temperature = WorldHooks.temperature(at);
        var fitting = new ArrayList<Entry>();
        for (Entry e : entries) if (fits(e, biome, temperature, ground)) fitting.add(e);
        if (fitting.isEmpty()) return;
        int total = fitting.stream().mapToInt(Entry::weight).sum(), roll = random.nextInt(Math.max(1, total));
        Entry pick = fitting.getLast();
        for (Entry e : fitting) if ((roll -= e.weight()) < 0) { pick = e; break; }
        double radius = c.getDouble("count-radius", 48);
        int same = 0, animals = 0;
        for (Entity e : world.getNearbyEntities(at, radius, radius, radius, Animals.class::isInstance)) {
            animals++;
            if (e.getType() == pick.type()) same++;
        }
        if (same >= c.getInt("max-nearby", 6) || animals >= c.getInt("max-animals", 30)) return;
        int count = pick.min() + random.nextInt(Math.max(1, pick.max() - pick.min() + 1));
        if (pick.type().getEntityClass() == null || !org.bukkit.entity.LivingEntity.class.isAssignableFrom(pick.type().getEntityClass())) return;
        @SuppressWarnings("unchecked")
        Class<? extends org.bukkit.entity.LivingEntity> kind = (Class<? extends org.bukkit.entity.LivingEntity>) pick.type().getEntityClass();
        for (int i = 0; i < count; i++) {
            Location spot = at.clone().add(random.nextDouble() * 4 - 2, 0, random.nextDouble() * 4 - 2);
            spot.setY(world.getHighestBlockYAt(spot.getBlockX(), spot.getBlockZ(), HeightMap.MOTION_BLOCKING_NO_LEAVES) + 1);
            if (!spot.getBlock().isPassable()) continue;
            boolean baby = random.nextDouble() < pick.babies();
            world.spawn(spot, kind, SpawnReason.NATURAL, true, entity -> {
                if (baby && entity instanceof Ageable young) young.setBaby();
            });
        }
    }

    private static boolean fits(Entry e, String biome, double temperature, Block ground) {
        if (!e.biomes().isEmpty() && e.biomes().stream().noneMatch(biome::contains)) return false;
        if (!Double.isNaN(temperature) && (temperature < e.minTemp() || temperature > e.maxTemp())) return false;
        Material top = ground.getType();
        if (top == Material.WATER || top == Material.LAVA || Tag.LEAVES.isTagged(top)) return false;
        return switch (e.ground()) {
            case "sand" -> Tag.SAND.isTagged(top);
            case "grass" -> top == Material.GRASS_BLOCK || top == Material.PODZOL || top == Material.MYCELIUM || top == Material.SNOW_BLOCK || top == Material.SNOW;
            default -> top.isSolid() || top == Material.SNOW;
        };
    }

    private List<Entry> entries(List<Map<?, ?>> rows) {
        var list = new ArrayList<Entry>();
        for (Map<?, ?> row : rows) {
            EntityType type;
            try {
                type = EntityType.valueOf(String.valueOf(row.get("type")).toUpperCase(Locale.ROOT));
            } catch (IllegalArgumentException ex) {
                plugin.getLogger().warning("seasons.animals: unknown animal " + row.get("type"));
                continue;
            }
            List<?> group = row.get("group") instanceof List<?> g ? g : List.of(1, 3);
            List<String> biomes = row.get("biomes") instanceof List<?> b ? b.stream().map(String::valueOf).toList() : List.of();
            list.add(new Entry(type, number(row.get("weight"), 1).intValue(), number(group.get(0), 1).intValue(),
                    number(group.size() > 1 ? group.get(1) : group.get(0), 3).intValue(), biomes,
                    number(row.get("min-temperature"), Double.NEGATIVE_INFINITY).doubleValue(),
                    number(row.get("max-temperature"), Double.POSITIVE_INFINITY).doubleValue(),
                    number(row.get("babies"), 0).doubleValue(), String.valueOf(row.get("ground") == null ? "any" : row.get("ground"))));
        }
        return list;
    }

    private static Number number(Object value, Number fallback) {
        return value instanceof Number n ? n : fallback;
    }

    /** Out of season, some natural spawns do not happen. Runs before Fauna dresses the animal. */
    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void fewer(CreatureSpawnEvent event) {
        if (event.getSpawnReason() != SpawnReason.NATURAL || !(event.getEntity() instanceof Animals)) return;
        var c = config();
        if (!seasons.enabled() || c == null || !c.getBoolean("enabled", true)) return;
        String season = WorldHooks.season(event.getEntity().getWorld());
        if (season == null) return;
        double skip = c.getDouble("fewer." + season + "." + event.getEntityType().name(), 0);
        if (skip > 0 && random.nextDouble() < skip) event.setCancelled(true);
    }
}
