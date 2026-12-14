package net.ucucraft.mobs.companion;

import io.papermc.paper.entity.TeleportFlag;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.ucucraft.mobs.companion.Steed.Special;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeModifier;
import org.bukkit.entity.*;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.util.Vector;

import java.util.*;

/**
 * What happens under a rider. Land animals are steered by the rider's own client, as a horse is, so they answer at
 * once. The server only changes the numbers the client reads: speed, gravity and effects. The turtle is steered here.
 */
final class Riding {
    static final String SEAT = "ucm_seat", RAFT = "ucm_raft";
    private final JavaPlugin plugin;
    private final Wardrobe wardrobe;
    private final NamespacedKey pace, weight;
    private final Map<UUID, Set<UUID>> bowled = new HashMap<>();
    boolean specials = true;

    Riding(JavaPlugin plugin, Wardrobe wardrobe) {
        this.plugin = plugin;
        this.wardrobe = wardrobe;
        pace = new NamespacedKey(plugin, "steed_pace");
        weight = new NamespacedKey(plugin, "steed_weight");
    }

    static Vector ahead(double yaw) {
        double turn = Math.toRadians(yaw);
        return new Vector(-Math.sin(turn), 0, Math.cos(turn));
    }

    /** Stamina lasts this many seconds at a gallop, and comes back a little faster than it goes. */
    static double breath(double stamina, boolean galloping, double seconds) {
        return Math.clamp(stamina + (galloping ? -1 / (20 * seconds) : 1 / (14 * seconds)), 0, 1);
    }

    private static double lungs(Steed steed) {
        return switch (steed) {
            case SANDRUNNER -> 14;
            case SAILWING_MANTA -> 10;
            case VERDANT_ELEPHANT, WOOLLY_MAMMOTH, ISLEBACK_TURTLE -> 6;
            default -> 9;
        };
    }

    void tick(Mount m, int tick) {
        Player driver = m.driver();
        if (driver != m.driver) {
            if (m.driver != null) release(m);
            m.driver = driver;
            base(m.animal, Attribute.MOVEMENT_SPEED, driver == null ? m.steed.wild : m.steed.ridden);
            m.cruise = m.swing = 0;
        }
        if (m.rested > 0) m.rested--;
        var here = m.animal.getLocation();
        m.speed = m.last == null || m.last.getWorld() != here.getWorld() ? 0 : Math.hypot(here.getX() - m.last.getX(), here.getZ() - m.last.getZ());
        m.last = here;
        var input = driver == null ? null : driver.getCurrentInput();
        boolean reins = driver != null && m.tame() && m.saddle != null;
        if (reins) {
            if (m.stamina <= 0) m.tired = true;
            if (m.stamina > .3) m.tired = false;
            m.galloping = input.isSprint() && input.isForward() && !m.tired && m.charging == 0;
        } else m.galloping = false;
        m.stamina = breath(m.stamina, m.galloping, lungs(m.steed));
        if (m.steed.raft()) {
            if (reins || tick % 2 == 0) drift(m, reins ? input : null);
        } else if (m.steed.swims()) {
            if (reins || tick % 2 == 0) glide(m, driver, reins ? input : null);
        } else if (reins) drive(m, driver, input, tick);
        carry(m);
        if (reins && tick % 4 == 0 && (m.stamina < 1 || m.rested > 0)) driver.sendActionBar(gauge(m));
        if (tick % 20 == 0) comfort(m);
    }

    private static Component gauge(Mount m) {
        int full = (int) Math.round(m.stamina * 12);
        return Component.text("▮".repeat(full), m.tired ? NamedTextColor.RED : NamedTextColor.GOLD)
                .append(Component.text("▮".repeat(12 - full), NamedTextColor.DARK_GRAY));
    }

    // ---------------------------------------------------------------- land

    private void drive(Mount m, Player driver, Input input, int tick) {
        LivingEntity animal = m.animal;
        Location at = animal.getLocation();
        Vector way = ahead(at.getYaw());
        double factor = (m.galloping ? m.steed.gallop : 1) * (m.charging > 0 ? 2.1 : 1) * footing(m, at);
        share(animal, Attribute.MOVEMENT_SPEED, pace, factor - 1);
        if (m.steed == Steed.GREAT_SALAMANDER) climb(m, input, at, way, tick);
        if (m.charging > 0) charge(m, driver, at, way);
        else if (m.steed.giant() && tick % 10 == 0 && m.speed > .1) trample(m, driver, at, way);
        if (at.getBlock().getType() == Material.LAVA && molten(m) && input.isForward() && tick % 2 == 0)
            animal.setVelocity(way.clone().multiply(m.galloping ? .34 : .24).setY(animal.getVelocity().getY()));
    }

    /** Each animal is at its best on the ground it comes from. */
    private static double footing(Mount m, Location at) {
        Material below = at.clone().subtract(0, .3, 0).getBlock().getType(), here = at.getBlock().getType();
        return switch (m.steed) {
            case SANDRUNNER -> Tag.SAND.isTagged(below) || below.name().contains("SANDSTONE") ? 1.18 : 1;
            case WOOLLY_MAMMOTH -> below.name().contains("SNOW") || here == Material.SNOW || Tag.ICE.isTagged(below) ? 1.2 : 1;
            case VERDANT_ELEPHANT -> here == Material.WATER ? 1.2 : 1;
            default -> 1;
        };
    }

    boolean molten(Mount m) { return m.steed == Steed.GREAT_SALAMANDER && m.coat.endsWith("__ember"); }
    boolean watery(Mount m) { return m.steed == Steed.GREAT_SALAMANDER && !m.coat.endsWith("__ember"); }

    /** Up with the forward key, hold still without it, let go by backing off. */
    private void climb(Mount m, Input input, Location at, Vector way, int tick) {
        LivingEntity animal = m.animal;
        double front = animal.getWidth() / 2 + .3;
        boolean low = solid(at, way, front, .15), high = solid(at, way, front, 1.15);
        boolean on = m.climbing ? low || high && !animal.isOnGround() : low && high;
        if (!on || input.isBackward()) {
            if (m.climbing) letGo(m);
            return;
        }
        if (input.isForward()) {
            m.climbing = true;
            share(animal, Attribute.GRAVITY, weight, 0);
            if (tick % 4 == 0 || !animal.hasPotionEffect(PotionEffectType.LEVITATION))
                animal.addPotionEffect(new PotionEffect(PotionEffectType.LEVITATION, 10, m.galloping ? 5 : 3, true, false, false));
            if (tick % 8 == 0) at.getWorld().playSound(at, Sound.ENTITY_FROG_STEP, SoundCategory.NEUTRAL, .8f, .7f);
        } else if (m.climbing && animal.hasPotionEffect(PotionEffectType.LEVITATION)) {
            animal.removePotionEffect(PotionEffectType.LEVITATION);
            share(animal, Attribute.GRAVITY, weight, -1);
            animal.setVelocity(new Vector());
        }
    }

    private void letGo(Mount m) {
        m.climbing = false;
        m.animal.removePotionEffect(PotionEffectType.LEVITATION);
        share(m.animal, Attribute.GRAVITY, weight, 0);
    }

    private static boolean solid(Location at, Vector way, double out, double up) {
        var block = at.clone().add(way.getX() * out, up, way.getZ() * out).getBlock();
        return !block.isPassable() && !block.isLiquid();
    }

    void release(Mount m) {
        m.galloping = false;
        m.charging = 0;
        bowled.remove(m.animal.getUniqueId());
        share(m.animal, Attribute.MOVEMENT_SPEED, pace, 0);
        letGo(m);
    }

    private static void base(LivingEntity animal, Attribute key, double value) {
        var found = animal.getAttribute(key);
        if (found != null) found.setBaseValue(value);
    }

    /** A change the client hears about only when it happens. Nothing here is saved with the animal. */
    private static void share(LivingEntity animal, Attribute key, NamespacedKey name, double change) {
        var value = animal.getAttribute(key);
        if (value == null) return;
        var old = value.getModifier(name);
        if (old == null ? Math.abs(change) < .001 : Math.abs(old.getAmount() - change) < .001) return;
        if (old != null) value.removeModifier(name);
        if (Math.abs(change) >= .001) value.addTransientModifier(new AttributeModifier(name, change, AttributeModifier.Operation.MULTIPLY_SCALAR_1));
    }

    // ---------------------------------------------------------------- specials

    void special(Mount m, Player driver) {
        Special kind = m.steed.special;
        if (!specials || kind == Special.NONE || m.rested > 0 || m.charging > 0 || m.climbing || m.saddle == null || !m.tame()) return;
        if (m.stamina < .25) {
            m.animal.getWorld().playSound(m.animal.getLocation(), Sound.ENTITY_HORSE_BREATHE, SoundCategory.NEUTRAL, 1, .7f);
            return;
        }
        m.stamina -= .25;
        m.rested = kind.rest;
        Location at = m.animal.getLocation();
        if (kind == Special.CHARGE) {
            m.charging = 28;
            bowled.put(m.animal.getUniqueId(), new HashSet<>());
            m.animal.setVelocity(ahead(at.getYaw()).multiply(.7).setY(.12));
            at.getWorld().playSound(at, Sound.ENTITY_HOGLIN_ANGRY, SoundCategory.NEUTRAL, 1.2f, .8f);
            at.getWorld().spawnParticle(Particle.CAMPFIRE_COSY_SMOKE, at, 8, .5, .1, .5, .01);
            return;
        }
        perform(m, driver, null);
    }

    /** An animal left alone answers whoever hits it. */
    void defend(Mount m, LivingEntity attacker) {
        if (!specials || m.steed.special == Special.NONE || m.rested > 0 || !m.adult || attacker.getLocation().distanceSquared(m.animal.getLocation()) > 30) return;
        m.rested = m.steed.special.rest + 20;
        Location at = m.animal.getLocation(), to = attacker.getLocation();
        float yaw = (float) Math.toDegrees(Math.atan2(at.getX() - to.getX(), to.getZ() - at.getZ()));
        m.animal.setRotation(m.steed.special.behind ? yaw + 180 : yaw, 0);
        perform(m, null, attacker);
    }

    private void perform(Mount m, Player driver, LivingEntity only) {
        Special kind = m.steed.special;
        wardrobe.act(m.animal, "special");
        var world = m.animal.getWorld();
        world.playSound(m.animal.getLocation(), m.steed.voice, SoundCategory.NEUTRAL, 1.2f, m.steed.pitch * 1.1f);
        Bukkit.getScheduler().runTaskLater(plugin, () -> {
            if (!m.valid()) return;
            Location at = m.animal.getLocation();
            Vector way = ahead(at.getYaw()).multiply(kind.behind ? -1 : 1);
            double near = m.animal.getWidth() / 2;
            world.playSound(at, Sound.ENTITY_PLAYER_ATTACK_SWEEP, SoundCategory.NEUTRAL, 1.2f, .6f);
            world.spawnParticle(Particle.SWEEP_ATTACK, at.clone().add(way.clone().multiply(near + 1.4)).add(0, 1.2, 0), m.steed.giant() ? 5 : 2, .8, .3, .8, 0);
            for (var target : at.getNearbyLivingEntities(near + kind.reach)) {
                if (only != null ? target != only : !foe(m, driver, target)) continue;
                Vector to = target.getLocation().toVector().subtract(at.toVector()).setY(0);
                double far = to.length();
                if (far > near + kind.reach || far > .6 && to.clone().multiply(1 / far).dot(way) < .3) continue;
                hit(target, kind.damage, kind.shove, far > .1 ? to.multiply(1 / far) : way, driver != null ? driver : m.animal);
            }
        }, kind.lands);
    }

    private void charge(Mount m, Player driver, Location at, Vector way) {
        m.charging--;
        var world = at.getWorld();
        world.spawnParticle(Particle.CLOUD, at, 2, .4, .1, .4, .02);
        var met = bowled.computeIfAbsent(m.animal.getUniqueId(), k -> new HashSet<>());
        for (var target : at.clone().add(way.clone().multiply(1.6)).getNearbyLivingEntities(m.steed.special.reach * .7)) {
            if (!foe(m, driver, target) || !met.add(target.getUniqueId())) continue;
            Vector side = target.getLocation().toVector().subtract(at.toVector()).setY(0);
            // Thrown out of the way, to whichever side it stood.
            Vector across = new Vector(-way.getZ(), 0, way.getX());
            across.multiply(side.dot(across) < 0 ? -1 : 1);
            wardrobe.act(m.animal, "special");
            world.playSound(at, Sound.ENTITY_HOGLIN_ATTACK, SoundCategory.NEUTRAL, 1.2f, .8f);
            hit(target, m.steed.special.damage, m.steed.special.shove, across.add(way).normalize(), driver);
        }
        if (m.charging < 20 && solid(at, way, m.animal.getWidth() / 2 + .4, 1.4)) {
            m.charging = 0;
            world.playSound(at, Sound.ENTITY_RAVAGER_STUNNED, SoundCategory.NEUTRAL, .8f, 1.2f);
        }
    }

    private void trample(Mount m, Player driver, Location at, Vector way) {
        for (var target : at.clone().add(way.clone().multiply(1.2)).getNearbyLivingEntities(m.animal.getWidth() / 2, 1.2)) {
            if (!(target instanceof Enemy) || target.getHeight() > 2.1 || target.getWidth() > 1 || !foe(m, driver, target)) continue;
            Vector side = target.getLocation().toVector().subtract(at.toVector()).setY(0);
            hit(target, 4, .6, side.lengthSquared() > .01 ? side.normalize() : way, driver);
        }
    }

    private static void hit(LivingEntity target, double damage, double shove, Vector way, Entity source) {
        double health = target.getHealth();
        target.damage(damage, source);
        // A refused hit, for example on protected land, must not push either.
        if (target.getHealth() < health || target.isDead()) target.setVelocity(target.getVelocity().add(way.clone().multiply(shove)).setY(.28 + shove * .16));
    }

    /** Monsters, whoever hunts the riders, and players where they may fight. Never a villager, a pet or a farm animal. */
    private static boolean foe(Mount m, Player driver, LivingEntity target) {
        if (target == m.animal || target.isDead() || target == driver) return false;
        var riders = m.riders();
        if (target instanceof Player player) return driver != null && target.getWorld().getPVP() && !riders.contains(player)
                && (player.getGameMode() == GameMode.SURVIVAL || player.getGameMode() == GameMode.ADVENTURE);
        if (target instanceof Tameable pet && pet.isTamed()) return false;
        return target instanceof Enemy || target instanceof Mob mob && mob.getTarget() instanceof Player player && riders.contains(player);
    }

    // ---------------------------------------------------------------- water

    /** The back stays clear of the water, whether anyone steers or not. */
    private void drift(Mount m, Input input) {
        LivingEntity animal = m.animal;
        Location at = animal.getLocation();
        double yaw = at.getYaw(), go = 0, turn = 0;
        if (input != null) {
            go = input.isForward() ? m.steed.ridden * (m.galloping ? m.steed.gallop : 1) : input.isBackward() ? -.07 : 0;
            turn = (input.isRight() ? 1 : 0) - (input.isLeft() ? 1 : 0);
        }
        m.swing += (turn * 2.4 - m.swing) * .12;
        m.cruise += (go - m.cruise) * .05;
        if (Math.abs(m.cruise) < .003 && go == 0) m.cruise = 0;
        yaw += m.swing;
        Vector way = ahead(yaw);
        double surface = at.getWorld().getSeaLevel() - .12, reach = 3.2 * m.size;
        if (m.cruise != 0) {
            Vector bow = way.clone().multiply(Math.signum(m.cruise) * reach), side = new Vector(way.getZ(), 0, -way.getX()).multiply(1.5 * m.size);
            boolean open = deep(at.clone().add(bow), surface) && deep(at.clone().add(bow).add(side), surface) && deep(at.clone().add(bow).subtract(side), surface);
            // It stops at the shore and can always back away or turn.
            if (!open) m.cruise = Math.abs(m.cruise) < .02 ? 0 : m.cruise * .6;
        }
        animal.setRotation((float) yaw, 0);
        animal.setBodyYaw((float) yaw);
        double lift = Math.clamp((surface - 1.12 * m.size - at.getY()) * .2, -.12, .12);
        animal.setVelocity(way.multiply(m.cruise).setY(deep(at, surface) ? lift : 0));
        if (m.cruise > .08 && Math.random() < .3) at.getWorld().spawnParticle(Particle.SPLASH, at.clone().add(0, 1.2 * m.size, 0), 6, 1.6, .1, 1.6, .05);
    }

    /** The manta follows the eyes of its rider. With enough speed it breaks the surface and falls back in. */
    private void glide(Mount m, Player driver, Input input) {
        LivingEntity animal = m.animal;
        Location at = animal.getLocation();
        double surface = at.getWorld().getSeaLevel() - .12;
        boolean wet = wet(at.getWorld(), at.getBlockX(), (int) Math.floor(at.getY() + .3), at.getBlockZ());
        double yaw = at.getYaw(), pitch = at.getPitch();
        if (!wet) {
            // In the air it keeps its course and its nose follows the arc.
            var v = animal.getVelocity();
            double fall = animal.isOnGround() ? 0 : v.getY() - .075, keep = animal.isOnGround() ? .5 : .99;
            m.cruise = Math.max(m.cruise * keep, animal.isOnGround() && input != null && input.isForward() ? .12 : 0);
            Vector on = ahead(input == null ? yaw : yaw + Math.clamp(turn(yaw, driver.getYaw()), -5, 5));
            face(animal, yaw + (input == null ? 0 : Math.clamp(turn(yaw, driver.getYaw()), -5, 5)), Math.clamp(-Math.toDegrees(Math.atan2(fall, .4)), -50, 50));
            animal.setVelocity(on.multiply(m.cruise).setY(fall));
            m.airborne = true;
            return;
        }
        if (m.airborne) {
            m.airborne = false;
            at.getWorld().spawnParticle(Particle.SPLASH, at.clone().add(0, .5, 0), 60, 1.6, .2, 1.6, .2);
            at.getWorld().playSound(at, Sound.ENTITY_DOLPHIN_SPLASH, SoundCategory.NEUTRAL, 1.2f, .7f);
        }
        double go = 0, aim = 0;
        if (input != null) {
            go = input.isForward() ? m.steed.ridden * (m.galloping ? m.steed.gallop : 1) : input.isBackward() ? -.08 : 0;
            yaw += Math.clamp(turn(yaw, driver.getYaw()) * .18, -7, 7);
            aim = go == 0 ? 0 : driver.getPitch() * .85;
            if (input.isJump()) aim = Math.min(aim, -45);
        }
        m.cruise += (go - m.cruise) * .07;
        if (Math.abs(m.cruise) < .003 && go == 0) m.cruise = 0;
        pitch += Math.clamp((aim - pitch) * .2, -6, 6);
        double tilt = Math.toRadians(pitch), rise = -Math.sin(tilt) * m.cruise, below = surface - at.getY();
        // Slow ones stay under the surface. Only speed and a raised nose carry them through it.
        boolean leap = m.cruise > .38 && pitch < -14;
        if (!leap && below < .75) rise = Math.min(rise, (below - .75) * .2);
        if (leap && below < 1.2 && rise > 0) {
            rise = Math.max(rise, .86);
            if (input != null && below < .6) m.stamina = Math.max(0, m.stamina - .03);
        }
        // Without a rider it comes back up by itself, where its owner can find it.
        if (input == null) rise = Math.clamp((below - 1.1) * .05, -.08, .08);
        face(animal, yaw, pitch);
        animal.setVelocity(ahead(yaw).multiply(Math.cos(tilt) * m.cruise).setY(rise));
        if (m.cruise > .3 && Math.random() < .4) at.getWorld().spawnParticle(Particle.BUBBLE, at, 4, 1.2, .2, 1.2, .02);
    }

    /** Shortest way round, in degrees. */
    static double turn(double from, double to) {
        double d = (to - from) % 360;
        return d > 180 ? d - 360 : d < -180 ? d + 360 : d;
    }

    private static void face(LivingEntity animal, double yaw, double pitch) {
        animal.setRotation((float) yaw, (float) pitch);
        animal.setBodyYaw((float) yaw);
    }

    static boolean deep(Location at, double surface) {
        if (!at.isChunkLoaded() || !at.getWorld().getWorldBorder().isInside(at)) return false;
        int y = (int) Math.floor(surface);
        var world = at.getWorld();
        return wet(world, at.getBlockX(), y, at.getBlockZ()) && wet(world, at.getBlockX(), y - 1, at.getBlockZ()) && world.getBlockAt(at.getBlockX(), y + 1, at.getBlockZ()).isPassable();
    }

    private static boolean wet(World world, int x, int y, int z) {
        return world.getFluidData(x, y, z).getFluidType() == Fluid.WATER && world.getBlockAt(x, y, z).isPassable();
    }

    // ---------------------------------------------------------------- riders

    private void carry(Mount m) {
        for (int i = 0; i < m.seats.length; i++) {
            var seat = m.seats[i];
            if (seat == null) continue;
            if (!seat.isValid() || seat.getPassengers().isEmpty()) {
                seat.remove();
                m.seats[i] = null;
                continue;
            }
            var spot = spot(m, i);
            if (spot.getWorld() == seat.getWorld()) seat.teleport(spot, PlayerTeleportEvent.TeleportCause.PLUGIN, TeleportFlag.EntityState.RETAIN_PASSENGERS);
        }
    }

    private static Location spot(Mount m, int seat) {
        var at = m.animal.getLocation();
        double[] off = m.steed.seats.get(seat).at(m.animal.getBodyYaw(), m.steed.raft() ? 0 : m.animal.getPitch(), m.steed.drawn() * m.size);
        // A seated player's hips are a little above the thing they sit on.
        return new Location(at.getWorld(), at.getX() + off[0], at.getY() + off[1] - .1, at.getZ() + off[2], m.animal.getBodyYaw(), 0);
    }

    /** Take a place. Seat 0 holds the reins. */
    boolean board(Mount m, int seat, Player player) {
        if (seat == 0 && !m.steed.swims()) return m.animal.addPassenger(player);
        var chair = m.seats[seat];
        if (chair == null || !chair.isValid()) {
            chair = m.seats[seat] = m.animal.getWorld().spawn(spot(m, seat), ItemDisplay.class, d -> {
                d.setPersistent(false);
                d.setTeleportDuration(3);
                d.addScoreboardTag(SEAT);
                if (m.steed.swims()) d.addScoreboardTag(RAFT);
            });
        }
        return chair.addPassenger(player);
    }

    /** The first empty place, or -1. Only the owner may take the reins. */
    static int free(Mount m, boolean owner) {
        if (owner && m.driver() == null) return 0;
        for (int i = 1; i < m.seats.length; i++) if (m.seats[i] == null || m.seats[i].getPassengers().isEmpty()) return i;
        return -1;
    }

    /** Beside the animal, on firm ground. A back three blocks up is no place to fall from. */
    static Location beside(Mount m, Player player) {
        var at = m.animal.getLocation();
        double out = m.animal.getWidth() / 2 + .7;
        for (int turn : new int[]{90, -90, 180, 135, -135, 0}) {
            var spot = at.clone().add(ahead(at.getYaw() + turn).multiply(out));
            for (int y = 2; y >= -3; y--) {
                var feet = spot.getBlock().getRelative(0, y, 0);
                if (feet.isPassable() && !feet.isLiquid() && feet.getRelative(0, 1, 0).isPassable() && !feet.getRelative(0, -1, 0).isPassable()) {
                    var to = feet.getLocation().add(.5, 0, .5);
                    to.setYaw(player.getYaw());
                    to.setPitch(player.getPitch());
                    return to;
                }
            }
        }
        return null;
    }

    /** Once a second: what an animal shields itself and its riders from. */
    private void comfort(Mount m) {
        m.animal.setRemainingAir(m.animal.getMaximumAir());
        if (m.steed == Steed.WOOLLY_MAMMOTH || m.coat.endsWith("__frost")) {
            m.animal.setFreezeTicks(0);
            for (Player rider : m.riders()) rider.setFreezeTicks(0);
        }
        if (molten(m)) {
            m.animal.setFireTicks(0);
            for (Player rider : m.riders()) rider.addPotionEffect(new PotionEffect(PotionEffectType.FIRE_RESISTANCE, 50, 0, true, false, true));
        }
        if ((watery(m) || m.steed == Steed.SAILWING_MANTA) && m.animal.isInWater())
            for (Player rider : m.riders()) rider.addPotionEffect(new PotionEffect(PotionEffectType.WATER_BREATHING, 50, 0, true, false, true));
    }
}
