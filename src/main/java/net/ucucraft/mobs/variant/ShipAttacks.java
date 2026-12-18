package net.ucucraft.mobs.variant;

import net.ucucraft.mobs.pirate.Hulls.Hull;
import net.ucucraft.mobs.variant.Voyages.Swimmer;
import org.bukkit.*;
import org.bukkit.entity.Player;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

import java.util.*;

/** One warning per run, one damage clock per hull, even for a whole school. */
final class ShipAttacks {
    private static final int WARNING = 26, REST = 80;
    private final JavaPlugin plugin;
    private final Bodies bodies;
    private final Map<UUID, Integer> hits = new HashMap<>();

    static final class Run {
        final UUID ship;
        final int start;
        Vector mark;
        int hold;

        Run(UUID ship, int start, Vector mark) {
            this.ship = ship;
            this.start = start;
            this.mark = mark;
        }
    }

    ShipAttacks(JavaPlugin plugin, Bodies bodies) {
        this.plugin = plugin;
        this.bodies = bodies;
    }

    static double damage(double hp, double max, double share, double floor, double spare, double scale) {
        double leave = Math.max(1, max * Math.clamp(spare, 0, 1));
        double amount = Math.min(hp - leave, Math.max(floor, max * share * scale));
        return Double.isFinite(amount) ? Math.max(0, amount) : 0;
    }

    static boolean ready(int elapsed, int sinceHit, double distance, double reach) {
        return elapsed >= WARNING && sinceHit >= REST && distance <= reach;
    }

    void prune() { hits.values().removeIf(t -> Bukkit.getCurrentTick() - t >= REST); }

    /** A ship can turn out of the marked water. An angler that gets a grip moves with the keel. */
    Vector steer(Swimmer s, Player sailor, Hull hull, Location at, double surface, Collection<Swimmer> school) {
        var life = s.life;
        boolean whale = life.whale(), serpent = life == SeaLife.TIDECOIL_SERPENT, latch = life == SeaLife.GULPER_ANGLER;
        if (!serpent && life.mood != SeaLife.Mood.HUNT && !whale) return null;
        if (s.run == null && (s.cooldown > 0 || s.strike > 0 || whale && s.provoked == null)) return null;
        var config = plugin.getConfig();
        if (hull == null || !config.getBoolean("sea-encounters.ship-attacks", true) || !Voyages.mortal(sailor)
                || at.getWorld().getDifficulty() == Difficulty.PEACEFUL || !hull.sailing(sailor)
                || whale && !hull.id().equals(s.provoked) || s.run != null && !hull.id().equals(s.run.ship)) return stop(s);
        Vector mid = hull.middle();
        if (Voyages.depth(mid.toLocation(at.getWorld()), surface, 8) < 8) return stop(s);
        double hit = damage(hull.health(), hull.maximum(), config.getDouble("sea-encounters.damage-share", .05),
                config.getDouble("sea-encounters.damage-floor", 3), config.getDouble("sea-encounters.spare-below", .35), s.scale);
        if (hit <= .001) return stop(s);
        double room = s.entity.getWidth() / 2 + .22;
        Vector point = latch ? mid.clone().setY(Math.min(hull.keel(), surface - 1) - s.entity.getHeight())
                : hull.beside(at.toVector(), mid, room).setY(surface - s.life.draft(s.scale));
        int now = Bukkit.getCurrentTick(), since = now - hits.getOrDefault(hull.id(), now - REST);
        if (s.run == null) {
            if (since < REST || point.distanceSquared(at.toVector()) > (whale ? 900 : 400)
                    || school.stream().filter(other -> other.run != null && other.run.ship.equals(hull.id())).count() >= 2) return null;
            s.run = new Run(hull.id(), s.age, point.clone());
            at.getWorld().playSound(point.clone().setY(surface).toLocation(at.getWorld()), latch ? Sound.BLOCK_BUBBLE_COLUMN_WHIRLPOOL_INSIDE
                    : serpent ? Sound.ENTITY_ELDER_GUARDIAN_CURSE : whale ? Sound.ENTITY_DOLPHIN_AMBIENT_WATER : Sound.ENTITY_DOLPHIN_ATTACK,
                    SoundCategory.HOSTILE, 2.4f, serpent ? .65f : .85f);
        }
        Run run = s.run;
        int elapsed = s.age - run.start;
        double gap = point.distance(at.toVector()), reach = Math.max(1, s.scale * (serpent ? 1.65 : 1.3));
        if (run.hold > 0) {
            if (latch ? gap > reach + 1.5 : s.age >= run.hold) return stop(s);
            hull.drag(latch ? .80 : .88);
            if (s.age % 6 == 0) wake(at, point, surface, latch ? Particle.BUBBLE_COLUMN_UP : Particle.SNOWFLAKE);
            return latch ? point : null;
        }
        // Track the hull during the approach, then commit to the last patch of foam.
        if (elapsed < WARNING - 4) run.mark = point.clone();
        if (elapsed > (whale ? 100 : 70) || since < REST || run.mark.distanceSquared(point) > 64) return stop(s);
        if (elapsed <= WARNING && s.age % 4 == 0) {
            wake(at, run.mark, surface, latch ? Particle.BUBBLE_COLUMN_UP : serpent ? Particle.FISHING : Particle.SPLASH);
            if (!latch) wake(at, at.toVector(), surface, life == SeaLife.FROSTFIN_SHARK ? Particle.SNOWFLAKE : Particle.SPLASH);
        }
        if (serpent && elapsed == WARNING - 10) bodies.play(s.entity, "rear");
        if (ready(elapsed, since, gap, reach)) {
            if (whale) {
                hull.drag(.65);
                s.provoked = null;
            } else if (!hull.strike(s.entity, hit)) return stop(s);
            hits.put(hull.id(), now);
            at.getWorld().playSound(at, Sound.ENTITY_PLAYER_SPLASH_HIGH_SPEED, SoundCategory.HOSTILE, 2.5f, .65f);
            wake(at, point, surface, Particle.SPLASH);
            if (!serpent && !whale) bodies.strike(s.entity);
            if (serpent) Voyages.spit(s, sailor);
            if (latch || life == SeaLife.FROSTFIN_SHARK) {
                run.hold = s.age + 36;
                return point;
            }
            return stop(s);
        }
        // Rise from below, curl along the rail, or turn a fin in from the circling lane.
        if (elapsed < WARNING && latch) return point.clone().setY(point.getY() - 4 * (1 - elapsed / (double) WARNING));
        if (elapsed < 16 && serpent) return hull.beside(at.toVector(), mid, room + 3).setY(point.getY());
        return run.mark.clone();
    }

    private static void wake(Location at, Vector point, double surface, Particle kind) {
        at.getWorld().spawnParticle(kind, point.getX(), surface + (kind == Particle.BUBBLE_COLUMN_UP ? -.4 : .12),
                point.getZ(), 22, .6, .12, .6, .06);
    }

    static Vector stop(Swimmer s) {
        if (s.run != null) {
            s.run = null;
            s.cooldown = 120;
            s.angle += Math.PI;
        }
        return null;
    }
}
