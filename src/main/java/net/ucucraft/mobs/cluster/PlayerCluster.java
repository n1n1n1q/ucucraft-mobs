package net.ucucraft.mobs.cluster;

import java.util.List;

import org.bukkit.Location;
import org.bukkit.entity.Player;

/** A connected group of nearby players and the averaged location at its centre. */
public record PlayerCluster(List<Player> members, Location centroid) {

    public int size() {
        return members.size();
    }
}
