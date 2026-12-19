package net.ucucraft.mobs.swarm;

import java.util.List;
import java.util.random.RandomGenerator;

import eu.northsoft.bettermob.api.BetterMobAPI;
import net.ucucraft.mobs.cluster.ClusterFinder;
import net.ucucraft.mobs.cluster.PlayerCluster;
import net.ucucraft.mobs.difficulty.DifficultyService;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.mob.MobTags.Origin;
import net.ucucraft.mobs.scaling.SpawnGuard;
import net.ucucraft.mobs.variant.Warbands;
import org.bukkit.Difficulty;
import org.bukkit.GameRules;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

/**
 * Encounters: on a fixed interval each cluster of nearby players may meet a war band of the land's own
 * mobs (see {@link Warbands}). Its size follows the number of players, the world's difficulty and the
 * local difficulty, which comes from the era and gear of the players nearby. Nobody is told it is
 * coming. Its mobs are tagged {@link Origin#SWARM} and carry a reward table, so killing them drops
 * class scrolls and runesmith runes. Where the land has no mobs of its own the configured types come.
 */
public final class SwarmService {

    private final JavaPlugin plugin;
    private final ClusterFinder clusters;
    private final BetterMobAPI engine;
    private final MobTags tags;
    private final SpawnGuard guard;
    private final DifficultyService difficulty;
    private final RandomGenerator random;
    private Warbands warbands;

    private BukkitTask task;
    private ConfigurationSection config;
    private boolean enabled = true;
    private long intervalTicks = 20L * 600;
    private double linkRadius = 160.0;
    private int minPlayers = 1;
    private double perClusterChance = 1.0;
    private List<String> mobs = List.of();
    private double spawnRadius = 12.0;
    private String rewardTable = "swarm";

    public SwarmService(JavaPlugin plugin, ClusterFinder clusters, BetterMobAPI engine, MobTags tags,
                        SpawnGuard guard, DifficultyService difficulty, RandomGenerator random) {
        this.plugin = plugin;
        this.clusters = clusters;
        this.engine = engine;
        this.tags = tags;
        this.guard = guard;
        this.difficulty = difficulty;
        this.random = random;
    }

    public void warbands(Warbands warbands) { this.warbands = warbands; }

    public void reload(ConfigurationSection section) {
        config = section;
        enabled = section.getBoolean("enabled", true);
        intervalTicks = Math.max(1L, section.getLong("interval-seconds", 600)) * 20L;
        ConfigurationSection cluster = section.getConfigurationSection("cluster");
        linkRadius = (cluster != null ? cluster.getDouble("radius-chunks", 10) : 10) * 16.0;
        minPlayers = Math.max(1, cluster != null ? cluster.getInt("min-players", 1) : 1);
        perClusterChance = section.getDouble("per-cluster-chance", 1.0);
        mobs = section.getStringList("mobs");
        spawnRadius = section.getDouble("spawn-radius", 12.0);
        rewardTable = section.getString("reward-table", "swarm");
        reschedule();
    }

    public void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
    }

    private void reschedule() {
        stop();
        if (enabled) task = plugin.getServer().getScheduler().runTaskTimer(plugin, this::tick, intervalTicks, intervalTicks);
    }

    private void tick() {
        for (World world : plugin.getServer().getWorlds()) {
            if (world.getDifficulty() == Difficulty.PEACEFUL || !Boolean.TRUE.equals(world.getGameRuleValue(GameRules.SPAWN_MOBS))) continue;
            for (PlayerCluster cluster : clusters.find(world, linkRadius, minPlayers)) {
                var fighters = cluster.members().stream().filter(SwarmService::fighting).toList();
                if (!fighters.isEmpty() && random.nextDouble() < perClusterChance) raise(fighters, cluster.centroid());
            }
        }
    }

    private static boolean fighting(Player player) {
        return switch (player.getGameMode()) {
            case SURVIVAL, ADVENTURE -> !player.isDead();
            default -> false;
        };
    }

    /** Forces an encounter on the cluster the player belongs to. Returns false when nothing could come. */
    public boolean forceAt(Player player) {
        for (PlayerCluster cluster : clusters.find(player.getWorld(), linkRadius, 1)) {
            if (cluster.members().contains(player)) return raise(cluster.members(), cluster.centroid()) > 0;
        }
        return false;
    }

    private int raise(List<Player> players, Location centroid) {
        double local = difficulty.localDifficulty(centroid);
        double points = Warbands.size(config, players.size(), local, centroid.getWorld().getDifficulty());
        if (points < 1) return 0;
        String captainTable = config.getString("captain-reward-table", rewardTable);
        int coming = warbands == null ? 0 : warbands.raise(players, points, local, config,
                (mob, captain) -> tags.setRewardTable(mob, captain ? captainTable : rewardTable));
        return coming > 0 ? coming : fallback(centroid, (int) Math.round(points));
    }

    /** The configured types around the players, where the land has no mobs of its own. */
    private int fallback(Location centre, int count) {
        if (mobs.isEmpty()) return 0;
        int spawned = 0;
        for (int i = 0; i < count; i++) {
            String type = mobs.get(random.nextInt(mobs.size()));
            double angle = random.nextDouble() * Math.PI * 2, distance = spawnRadius * (.6 + .4 * random.nextDouble());
            Entity entity = guard.spawn(engine, type, centre.clone().add(Math.cos(angle) * distance, 0, Math.sin(angle) * distance), Origin.SWARM);
            if (entity != null) {
                spawned++;
                tags.setRewardTable(entity, rewardTable);
            }
        }
        return spawned;
    }
}
