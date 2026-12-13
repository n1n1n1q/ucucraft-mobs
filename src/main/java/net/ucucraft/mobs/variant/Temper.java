package net.ucucraft.mobs.variant;

import net.ucucraft.mobs.variant.Roster.Variant;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

import java.util.*;

/**
 * One warning, one straight rush, then back to grazing. A boar does not know when to stop: it overshoots, skids round
 * and comes again, up to three times. Never replace feeding or riding goals.
 */
final class Temper implements Listener {
    private static final int PAW = 16, REST = 160, GALLOP = 26, SKID = 8, RUSHES = 3;
    private final Bodies bodies;
    private final Map<UUID, Guard> guards = new HashMap<>();
    private int tick;
    boolean enabled;

    private static final class Guard {
        final Animals animal;
        final String trait;
        Player target;
        Vector aim;
        int start, ready, rushes;
        boolean crowded, hit;

        Guard(Animals animal, String trait) {
            this.animal = animal;
            this.trait = trait;
        }
    }

    Temper(JavaPlugin plugin, Bodies bodies) {
        this.bodies = bodies;
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this::step, 1, 1);
    }

    void watch(Animals animal, Variant v) {
        if (Set.of("bristle", "butt", "dash").contains(v.trait()))
            guards.put(animal.getUniqueId(), new Guard(animal, v.trait()));
    }

    private boolean free(Animals a) {
        return enabled && a.hasAI() && a.isAdult() && !a.isLeashed() && !a.isInsideVehicle()
                && a.getPassengers().isEmpty() && !a.isLoveMode() && !a.isInWater()
                && !(a instanceof Pig pig && pig.hasSaddle()) && a.getWorld().getDifficulty() != Difficulty.PEACEFUL;
    }

    private static boolean mortal(Animals a, Player p) {
        return p.isOnline() && !p.isDead() && !p.isInvulnerable() && a.getWorld() == p.getWorld()
                && (p.getGameMode() == GameMode.SURVIVAL || p.getGameMode() == GameMode.ADVENTURE);
    }

    private static boolean feeding(Animals a, Player p) {
        return a.isBreedItem(p.getInventory().getItemInMainHand()) || a.isBreedItem(p.getInventory().getItemInOffHand());
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void hurt(EntityDamageByEntityEvent event) {
        if (event.getFinalDamage() <= 0 || !(event.getEntity() instanceof Animals a)
                || !(event.getDamageSource().getCausingEntity() instanceof Player player)) return;
        var g = guards.get(a.getUniqueId());
        if (g != null && !g.trait.equals("dash") && a.isAdult()) warn(g, player);
        if (!(a instanceof Pig) || a.isAdult()) return;
        for (Pig pig : a.getLocation().getNearbyEntitiesByType(Pig.class, 7)) {
            var parent = guards.get(pig.getUniqueId());
            if (parent != null && warn(parent, player)) break;
        }
    }

    private boolean warn(Guard g, Player player) {
        var a = g.animal;
        if (tick < g.ready || !a.isValid() || !bodies.wearing(a) || !free(a) || !mortal(a, player)
                || a.getLocation().distanceSquared(player.getLocation()) > 49 || !a.hasLineOfSight(player)) return false;
        g.start = tick;
        g.ready = tick + REST;
        g.target = player;
        g.aim = null;
        g.rushes = 1;
        g.hit = false;
        bodies.act(a, "paw");
        a.getWorld().playSound(a.getLocation(), a instanceof Pig ? Sound.ENTITY_PIG_AMBIENT : Sound.ENTITY_SHEEP_AMBIENT,
                SoundCategory.NEUTRAL, 1.2f, .6f);
        return true;
    }

    private void step() {
        tick++;
        for (var it = guards.values().iterator(); it.hasNext();) {
            Guard g = it.next();
            Animals a = g.animal;
            if (!a.isValid() || a.isDead() || !bodies.wearing(a)) {
                it.remove();
                continue;
            }
            if (g.target != null) {
                if (!free(a) || !mortal(a, g.target) || !rush(g)) g.target = null;
            } else if (tick % 10 == 0 && !g.trait.equals("butt") && free(a)) nearby(g);
        }
    }

    private void nearby(Guard g) {
        var a = g.animal;
        var at = a.getLocation();
        boolean dash = g.trait.equals("dash");
        double reach = dash ? 5 : 4;
        for (Player p : at.getNearbyPlayers(reach)) {
            Location here = p.getLocation();
            if (!mortal(a, p) || at.distanceSquared(here) > reach*reach || p.isSneaking() || feeding(a, p) || !a.hasLineOfSight(p)) continue;
            if (!dash) {
                if (!g.crowded) warn(g, p);
                g.crowded = true;
            } else if (tick >= g.ready) {
                Vector away = at.toVector().subtract(here.toVector()).setY(0);
                if (away.lengthSquared() < .01) continue;
                Location to = at.clone().add(away.normalize().multiply(6));
                if (to.isChunkLoaded() && a.getWorld().getWorldBorder().isInside(to)) a.getPathfinder().moveTo(to, 1.8);
                g.ready = tick + 60;
            }
            return;
        }
        g.crowded = false;
    }

    private boolean rush(Guard g) {
        var a = g.animal;
        Player p = g.target;
        int age = tick - g.start;
        Location at = a.getLocation(), to = p.getLocation();
        if (a instanceof Pig) return gallop(g, age, at, to);
        if (age >= PAW + 6 || at.distanceSquared(to) > 100 || !a.hasLineOfSight(p)) return false;
        var delta = to.toVector().subtract(at.toVector()).setY(0);
        if (g.aim == null) {
            if (delta.lengthSquared() < .001) return false;
            g.aim = delta.clone().normalize();
        }
        a.getPathfinder().stopPathfinding();
        float yaw = at.clone().setDirection(g.aim).getYaw();
        a.setRotation(yaw, 0);
        a.setBodyYaw(yaw);
        if (age < PAW) return true;
        if (delta.dot(g.aim) < 0) return false;
        if (at.distanceSquared(to) < 1.65 && a.isOnGround()) {
            bodies.strike(a);
            p.damage(3, a);
            return false;
        }
        if (!a.isOnGround() || !at.add(g.aim).isChunkLoaded()) return false;
        a.setVelocity(g.aim.clone().multiply(.53).setY(a.getVelocity().getY()));
        return true;
    }

    /** Full tilt past the target, a skid, and round again. Rocks and water end it. */
    private boolean gallop(Guard g, int age, Location at, Location to) {
        var a = g.animal;
        World world = a.getWorld();
        if (at.distanceSquared(to) > 400) return false;
        if (g.aim == null || age < PAW - 3 && g.rushes == 1) {
            var way = to.toVector().subtract(at.toVector()).setY(0);
            if (way.lengthSquared() > .01) g.aim = way.normalize();
            if (g.aim == null) return false;
        }
        a.getPathfinder().stopPathfinding();
        float yaw = at.clone().setDirection(g.aim).getYaw();
        a.setRotation(yaw, 0);
        a.setBodyYaw(yaw);
        if (age < PAW) {
            if (age % 4 == 0) world.spawnParticle(Particle.CLOUD, at.clone().add(g.aim.clone().multiply(1.3)).add(0, .6, 0), 3, .12, .05, .12, .02);
            if (age % 5 == 0) world.spawnParticle(Particle.BLOCK, at, 6, .3, .05, .3, at.clone().subtract(0, .3, 0).getBlock().getBlockData());
            return true;
        }
        if (age >= PAW + GALLOP + SKID) {
            // Still angry, and someone is still there.
            if (g.rushes >= RUSHES || at.distanceSquared(to) > 144 || !a.hasLineOfSight(g.target)) return false;
            g.rushes++;
            g.start = tick - PAW / 2;
            g.ready = tick + REST;
            g.aim = null;
            g.hit = false;
            bodies.act(a, "paw");
            world.playSound(at, Sound.ENTITY_HOGLIN_ANGRY, SoundCategory.NEUTRAL, .9f, 1.5f);
            return true;
        }
        Location ahead = at.clone().add(g.aim.clone().multiply(1.1));
        if (!ahead.isChunkLoaded() || a.isInWater()) return false;
        var ground = at.clone().subtract(0, .3, 0).getBlock();
        boolean wall = !ahead.clone().add(0, 1.1, 0).getBlock().isPassable();
        boolean edge = ahead.getBlock().isPassable() && ahead.clone().subtract(0, 1, 0).getBlock().isPassable()
                && ahead.clone().subtract(0, 3, 0).getBlock().isPassable();
        if ((wall || edge) && age < PAW + GALLOP) {
            g.start = tick - PAW - GALLOP;
            if (wall) {
                world.playSound(at, Sound.ENTITY_RAVAGER_STUNNED, SoundCategory.NEUTRAL, .5f, 1.7f);
                bodies.play(a, "hurt");
            }
            return true;
        }
        if (!g.hit && a.getBoundingBox().expand(.45, .3, .45).overlaps(g.target.getBoundingBox())) {
            g.hit = true;
            bodies.strike(a);
            g.target.damage(4, a);
        }
        double skid = age < PAW + GALLOP ? 1 : 1 - (age - PAW - GALLOP + 1) / (double) SKID;
        double up = a.isOnGround() && !ahead.getBlock().isPassable() ? .42 : a.getVelocity().getY();
        a.setVelocity(g.aim.clone().multiply(.5 * skid).setY(up));
        if (age % 2 == 0) world.spawnParticle(Particle.BLOCK, at, skid < 1 ? 14 : 5, .3, .05, .3, ground.getBlockData());
        return true;
    }

    /** Cancelled hits and shields do not throw the player. */
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void toss(EntityDamageByEntityEvent event) {
        if (event.getFinalDamage() <= 0 || !(event.getEntity() instanceof Player player)) return;
        var g = guards.get(event.getDamager().getUniqueId());
        if (g != null && g.target == player && g.aim != null && tick - g.start >= PAW && free(g.animal))
            player.setVelocity(g.aim.clone().multiply(.68).setY(.28));
    }
}
