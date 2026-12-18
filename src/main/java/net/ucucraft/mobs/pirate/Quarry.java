package net.ucucraft.mobs.pirate;

import anon.def9a2a4.blockships.ShipRegistry;
import anon.def9a2a4.blockships.ship.ShipInstance;
import org.bukkit.attribute.Attribute;
import org.bukkit.damage.DamageSource;
import org.bukkit.entity.Entity;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Player;
import org.bukkit.entity.Shulker;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** A player's BlockShips vessel. Shares one velocity sample between all its pursuers. */
final class Quarry extends Platform {
    private static final String COLLIDER = "corelib:mech:";
    private final ShipInstance ship;
    private List<BoundingBox> boxes;
    /** Half extents across and along the keel, and the hull's middle in the ship's own frame. */
    final double beam, length, midX, midZ;

    private Quarry(ShipInstance ship) {
        super(ship.vehicle.getLocation(), ship.physics.currentYaw);
        this.ship = ship;
        boxes = ship.colliderBoxes();
        double left = 0, right = 0, stern = 0, bow = 0;
        for (BoundingBox box : boxes) {
            Vector at = toLocal(box.getCenter());
            left = Math.min(left, at.getX() - .5);
            right = Math.max(right, at.getX() + .5);
            stern = Math.min(stern, at.getZ() - .5);
            bow = Math.max(bow, at.getZ() + .5);
        }
        beam = (right - left) / 2;
        length = (bow - stern) / 2;
        midX = (left + right) / 2;
        midZ = (stern + bow) / 2;
    }

    /** The ship this player sits in or stands on, or null. */
    static Quarry under(Player player) {
        UUID id = mechanism(player.getVehicle());
        if (id == null) {
            BoundingBox feet = player.getBoundingBox();
            feet = new BoundingBox(feet.getMinX(), feet.getMinY() - .6, feet.getMinZ(), feet.getMaxX(), feet.getMinY() + .1, feet.getMaxZ());
            for (Entity below : player.getWorld().getNearbyEntities(feet, e -> e instanceof Shulker)) {
                id = mechanism(below);
                if (id != null && ShipRegistry.byId(id) != null) break;
            }
        }
        ShipInstance ship = id == null ? null : ShipRegistry.byId(id);
        return ship == null || ship.vehicle == null || !ship.vehicle.isValid() ? null : new Quarry(ship);
    }

    /** The mechanism a collider belongs to. BlockShips uses the same id for its ship. */
    static UUID mechanism(Entity entity) {
        if (!(entity instanceof Shulker)) return null;
        for (String tag : entity.getScoreboardTags()) {
            if (!tag.startsWith(COLLIDER)) continue;
            int end = tag.indexOf(':', COLLIDER.length());
            try {
                return UUID.fromString(end < 0 ? tag.substring(COLLIDER.length()) : tag.substring(COLLIDER.length(), end));
            } catch (IllegalArgumentException ignored) {
                // Another plugin's tag with the same prefix.
            }
        }
        return null;
    }

    UUID id() { return ship.id; }
    boolean afloat() { return ShipRegistry.byId(ship.id) == ship && ship.vehicle != null && ship.vehicle.isValid() && !ship.isDying(); }

    boolean pilot(Player player) {
        return !ship.seatShulkers.isEmpty() && ship.seatShulkers.getFirst().equals(player.getVehicle());
    }

    private int updated = -1;

    void update() {
        int tick = org.bukkit.Bukkit.getCurrentTick();
        if (updated == tick) return;
        updated = tick;
        var at = ship.vehicle.getLocation();
        pose(at.getX(), at.getY(), at.getZ(), ship.physics.currentYaw);
        boxes = ship.colliderBoxes();
    }

    @Override List<BoundingBox> boxes() { return boxes; }
    Vector middle() { return toWorld(midX, 0, midZ); }
    double health() { return ship.vehicle.getHealth(); }
    double maxHealth() {
        var most = ship.vehicle.getAttribute(Attribute.MAX_HEALTH);
        return most == null ? ship.model.maxHealth : most.getValue();
    }

    void hit(double damage, LivingEntity source) { ship.vehicle.damage(damage, source); }

    /** Lines hold the hull back. The pilot keeps the helm but makes little way. */
    void drag(double keep) { ship.physics.currentSpeed *= (float) keep; }

    /** BlockShips charges a hit on any hull block to the whole ship. */
    static void strike(LivingEntity hull, double amount, DamageSource source) { hull.damage(amount, source); }

    List<Player> crew() {
        var aboard = new ArrayList<Player>();
        for (Player player : world.getPlayers()) {
            if (player.getLocation().toVector().distanceSquared(middle()) > (length + 6) * (length + 6)) continue;
            if (ship.id.equals(mechanism(player.getVehicle())) || holds(player.getLocation().toVector())) aboard.add(player);
        }
        return aboard;
    }
}
