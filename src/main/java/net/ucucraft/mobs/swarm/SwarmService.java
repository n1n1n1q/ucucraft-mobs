package net.ucucraft.mobs.swarm;

import java.util.List;
import java.util.random.RandomGenerator;

import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.ucucraft.mobs.cluster.ClusterFinder;
import net.ucucraft.mobs.cluster.PlayerCluster;
import net.ucucraft.mobs.hook.MythicHook;
import net.ucucraft.mobs.lang.LangManager;
import net.ucucraft.mobs.lang.Msg;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.mob.MobTags.Origin;
import net.ucucraft.mobs.scaling.SpawnGuard;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitTask;

/**
 * The swarm event: on a fixed interval it looks for clusters of nearby players and spawns a pack of
 * MythicMobs around each one. Those mobs are tagged {@link Origin#SWARM} and carry a reward table so
 * killing them drops class scrolls and runesmith runes.
 */
public final class SwarmService implements org.bukkit.event.Listener {

    private final JavaPlugin plugin;
    private final ClusterFinder clusters;
    private final MythicHook mythic;
    private final MobTags tags;
    private final SpawnGuard guard;
    private final LangManager lang;
    private final RandomGenerator random;

    private BukkitTask task;
    private boolean enabled = true;
    private long intervalTicks = 20L * 600;
    private double linkRadius = 160.0;
    private int minPlayers = 2;
    private double perClusterChance = 1.0;
    private List<String> mobs = List.of();
    private int baseCount = 4;
    private int perPlayerCount = 2;
    private int maxCount = 30;
    private double spawnRadius = 12.0;
    private int level = 1;
    private String rewardTable = "swarm";
    private boolean announce = true;

    public SwarmService(JavaPlugin plugin, ClusterFinder clusters, MythicHook mythic, MobTags tags,
                        SpawnGuard guard, LangManager lang, RandomGenerator random) {
        this.plugin = plugin;
        this.clusters = clusters;
        this.mythic = mythic;
        this.tags = tags;
        this.guard = guard;
        this.lang = lang;
        this.random = random;
    }

    public void reload(ConfigurationSection section) {
        enabled = section.getBoolean("enabled", true);
        intervalTicks = Math.max(1L, section.getLong("interval-seconds", 600)) * 20L;
        ConfigurationSection cluster = section.getConfigurationSection("cluster");
        linkRadius = (cluster != null ? cluster.getDouble("radius-chunks", 10) : 10) * 16.0;
        minPlayers = cluster != null ? cluster.getInt("min-players", 2) : 2;
        perClusterChance = section.getDouble("per-cluster-chance", 1.0);
        mobs = section.getStringList("mobs");
        baseCount = section.getInt("base-count", 4);
        perPlayerCount = section.getInt("per-player-count", 2);
        maxCount = section.getInt("max-count", 30);
        spawnRadius = section.getDouble("spawn-radius", 12.0);
        level = section.getInt("level", 1);
        rewardTable = section.getString("reward-table", "swarm");
        announce = section.getBoolean("announce", true);
        reschedule();
    }

    @org.bukkit.event.EventHandler
    public void onJoin(org.bukkit.event.player.PlayerJoinEvent join) {
        Player player = join.getPlayer();
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            if (!player.isOnline()) return;
            double radius = Math.clamp(linkRadius, 1, 160);
            var center = player.getLocation();
            var nearby = player.getWorld().getNearbyEntitiesByType(org.bukkit.entity.LivingEntity.class, center, radius,
                    mob -> !mob.isDead() && mob.getLocation().distanceSquared(center) <= radius * radius
                            && tags.rewardTable(mob) != null);
            if (!nearby.isEmpty()) lang.send(player, Msg.SWARM_NEARBY,
                    Placeholder.unparsed("count", Integer.toString(nearby.size())));
        });
    }

    public void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
    }

    private void reschedule() {
        stop();
        if (enabled && !mobs.isEmpty()) {
            task = plugin.getServer().getScheduler().runTaskTimer(plugin, this::tick, intervalTicks, intervalTicks);
        }
    }

    private void tick() {
        for (World world : plugin.getServer().getWorlds()) {
            for (PlayerCluster cluster : clusters.find(world, linkRadius, minPlayers)) {
                if (random.nextDouble() < perClusterChance) {
                    spawn(cluster);
                }
            }
        }
    }

    /** Forces a swarm on the cluster the player belongs to. Returns false when they are not in one. */
    public boolean forceAt(Player player) {
        for (PlayerCluster cluster : clusters.find(player.getWorld(), linkRadius, minPlayers)) {
            if (cluster.members().contains(player)) {
                spawn(cluster);
                return true;
            }
        }
        return false;
    }

    private void spawn(PlayerCluster cluster) {
        if (mobs.isEmpty()) {
            return;
        }
        int count = Math.min(maxCount, baseCount + perPlayerCount * cluster.size());
        for (int i = 0; i < count; i++) {
            String type = mobs.get(random.nextInt(mobs.size()));
            guard.expect(Origin.SWARM);
            Entity entity = mythic.spawn(type, scatter(cluster.centroid()), level);
            guard.consume();
            if (entity != null) {
                tags.setRewardTable(entity, rewardTable);
            }
        }
        if (announce) {
            for (Player member : cluster.members()) {
                lang.send(member, Msg.SWARM_SPAWNED, Placeholder.unparsed("count", Integer.toString(count)));
            }
        }
    }

    private Location scatter(Location center) {
        double angle = random.nextDouble() * Math.PI * 2;
        double distance = random.nextDouble() * spawnRadius;
        return center.clone().add(Math.cos(angle) * distance, 0, Math.sin(angle) * distance);
    }
}
