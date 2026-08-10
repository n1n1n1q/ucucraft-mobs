package net.ucucraft.mobs.cluster;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.entity.Player;

/**
 * Groups online players into clusters using union-find: two players share a cluster when they sit
 * within the link radius of each other, so a chain of players forms one group even when the ends are
 * far apart. Player counts are small, so the O(n^2) pairing is comfortably cheap.
 */
public final class ClusterFinder {

    /** Clusters of at least {@code minMembers}, considering only players linked within {@code linkRadius} blocks. */
    public List<PlayerCluster> find(World world, double linkRadius, int minMembers) {
        List<Player> players = world.getPlayers();
        int n = players.size();
        int[] parent = new int[n];
        for (int i = 0; i < n; i++) {
            parent[i] = i;
        }

        double radiusSq = linkRadius * linkRadius;
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                if (planarDistanceSq(players.get(i).getLocation(), players.get(j).getLocation()) <= radiusSq) {
                    union(parent, i, j);
                }
            }
        }

        Map<Integer, List<Player>> groups = new HashMap<>();
        for (int i = 0; i < n; i++) {
            groups.computeIfAbsent(find(parent, i), k -> new ArrayList<>()).add(players.get(i));
        }

        List<PlayerCluster> clusters = new ArrayList<>();
        for (List<Player> members : groups.values()) {
            if (members.size() >= minMembers) {
                clusters.add(new PlayerCluster(members, centroid(members)));
            }
        }
        return clusters;
    }

    private static double planarDistanceSq(Location a, Location b) {
        double dx = a.getX() - b.getX();
        double dz = a.getZ() - b.getZ();
        return dx * dx + dz * dz;
    }

    private static Location centroid(List<Player> members) {
        double x = 0;
        double y = 0;
        double z = 0;
        for (Player player : members) {
            Location location = player.getLocation();
            x += location.getX();
            y += location.getY();
            z += location.getZ();
        }
        int size = members.size();
        return new Location(members.get(0).getWorld(), x / size, y / size, z / size);
    }

    private static int find(int[] parent, int i) {
        while (parent[i] != i) {
            parent[i] = parent[parent[i]];
            i = parent[i];
        }
        return i;
    }

    private static void union(int[] parent, int a, int b) {
        parent[find(parent, a)] = find(parent, b);
    }
}
