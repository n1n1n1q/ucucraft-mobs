package net.ucucraft.mobs.pirate;

import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.util.Vector;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Lets sea creatures know which ship a player is aboard and how much room it takes. Answers null without BlockShips. */
public final class Hulls {
    /** One ship this tick. Sideways and lengthways are measured from the middle of the hull. */
    public static final class Hull {
        private final Quarry ship;
        private Hull(Quarry ship) { this.ship = ship; }

        /** A point on an oval lane that stays the given distance outside the hull. */
        public Vector lane(double angle, double off) {
            return ship.toWorld(ship.midX + Math.cos(angle) * (ship.beam + off), 0, ship.midZ + Math.sin(angle) * (ship.length + off));
        }
        public double length() { return ship.length; }
        public double keel() { return ship.y - 2; }

        /** Horizontal way out for a body this wide, or null when it is already clear of the hull. */
        public Vector clear(Vector at, double room) {
            Vector local = ship.toLocal(at);
            double x = local.getX() - ship.midX, z = local.getZ() - ship.midZ;
            double side = ship.beam + room - Math.abs(x), end = ship.length + room - Math.abs(z);
            if (side <= 0 || end <= 0) return null;
            double[] out = side < end ? Platform.turn(x < 0 ? -1 : 1, 0, ship.yaw) : Platform.turn(0, z < 0 ? -1 : 1, ship.yaw);
            return new Vector(out[0], 0, out[1]);
        }

        /** The water beside the rail closest to someone on deck. */
        public Vector beside(Vector from, Vector sailor, double room) {
            double side = Math.signum(ship.toLocal(from).getX() - ship.midX + 1e-6);
            Vector spot = ship.toWorld(ship.midX + side * (ship.beam + room), 0, ship.toLocal(sailor).getZ());
            return spot.setY(sailor.getY());
        }
    }

    private record Seen(int tick, Quarry ship) {}
    private static final Map<UUID, Seen> KNOWN = new HashMap<>();
    private static int moved;

    private Hulls() {}

    public static Hull of(Player player) {
        if (!Pirates.possible()) return null;
        int now = Bukkit.getCurrentTick();
        if (moved != now) {
            moved = now;
            KNOWN.values().removeIf(seen -> now - seen.tick > 20);
            KNOWN.values().forEach(seen -> { if (seen.ship != null && seen.ship.afloat()) seen.ship.update(); });
        }
        Seen seen = KNOWN.computeIfAbsent(player.getUniqueId(), id -> new Seen(now, Quarry.under(player)));
        return seen.ship == null || !seen.ship.afloat() || seen.ship.world != player.getWorld() ? null : new Hull(seen.ship);
    }
}
