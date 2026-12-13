package net.ucucraft.mobs.variant;

import eu.northsoft.bettermob.api.BetterMobAPI;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.pirate.Hulls;
import net.ucucraft.mobs.scaling.SpawnGuard;
import net.ucucraft.mobs.variant.Roster.Variant;
import net.ucucraft.mobs.variant.SeaLife.Mood;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.util.Vector;

import java.util.*;
import java.util.function.Predicate;
import java.util.random.RandomGenerator;

/**
 * Meets players at sea with wildlife and steers it. Vanilla swimming goals ignore ships, so each creature's
 * own AI is off and this class sets its velocity. Nothing is saved with the world.
 */
final class Voyages {
    private static final class Swimmer {
        final LivingEntity entity;
        final Variant variant;
        final SeaLife life;
        final Sound sound;
        final int side;
        double angle;
        int age, cooldown = 60, leap, strike;
        Vector heading;
        boolean airborne;

        Swimmer(LivingEntity entity, Variant variant, RandomGenerator random) {
            this.entity = entity;
            this.variant = variant;
            life = SeaLife.of(variant.slug());
            sound = Registry.SOUNDS.getOrThrow(NamespacedKey.minecraft(life.sound));
            side = random.nextBoolean() ? 1 : -1;
            angle = random.nextDouble(2 * Math.PI);
            leap = 100 + random.nextInt(200);
            heading = new Vector(Math.cos(angle), 0, Math.sin(angle));
        }
    }

    private final JavaPlugin plugin;
    private final RandomGenerator random;
    private final BetterMobAPI engine;
    private final SpawnGuard guard;
    private final Bodies bodies;
    private final Map<UUID, Swimmer> swimmers = new HashMap<>();

    Voyages(JavaPlugin plugin, RandomGenerator random, BetterMobAPI engine, SpawnGuard guard, Bodies bodies) {
        this.plugin = plugin;
        this.random = random;
        this.engine = engine;
        this.guard = guard;
        this.bodies = bodies;
        Bukkit.getScheduler().runTaskTimer(plugin, this::steer, 1, 2);
    }

    /** Every spawned sea creature comes through here, including operator tests. */
    void adopt(LivingEntity entity, Variant v) {
        if (!(entity instanceof Mob mob)) return;
        mob.setAware(false);
        mob.setPersistent(false);
        mob.setRemoveWhenFarAway(false); // The steering loop removes it once nobody is near.
        mob.setSilent(true);
        mob.setGravity(false);
        mob.setCanPickupItems(false);
        swimmers.put(entity.getUniqueId(), new Swimmer(entity, v, random));
    }

    // ---------------------------------------------------------------- encounters

    void encounters(Roster roster, Predicate<Variant> installed) {
        var config = plugin.getConfig();
        if (!config.getBoolean("sea-encounters.enabled", true)) return;
        double chance = config.getDouble("sea-encounters.chance", .35);
        int cap = config.getInt("sea-encounters.nearby-cap", 12);
        for (Player player : Bukkit.getOnlinePlayers()) {
            World world = player.getWorld();
            if (world.getEnvironment() != World.Environment.NORMAL || !Boolean.TRUE.equals(world.getGameRuleValue(GameRules.SPAWN_MOBS))
                    || !mortal(player) || random.nextDouble() >= chance) continue;
            Location at = player.getLocation();
            double surface = world.getSeaLevel() - .1;
            if (!ocean(at) || at.getY() < surface - 12 || at.getY() > surface + 30) continue;
            if (swimmers.values().stream().filter(s -> s.entity.getWorld() == world
                    && s.entity.getLocation().distanceSquared(at) < 80 * 80).count() >= cap) continue;
            var options = roster.waters(waters(at)).stream().filter(v -> {
                Mood mood = SeaLife.of(v.slug()).mood;
                if (mood.hostile() && world.getDifficulty() == Difficulty.PEACEFUL) return false;
                return installed.test(v) && (mood != Mood.SOAR || world.isDayTime())
                        && swimmers.values().stream().noneMatch(s -> s.variant == v && s.life.orbit >= 10
                        && s.entity.getWorld() == world && s.entity.getLocation().distanceSquared(at) < 120 * 120);
            }).toList();
            if (!options.isEmpty()) arrive(player, Roster.pick(options, random), surface);
        }
    }

    static List<String> waters(Location at) {
        String biome = at.getBlock().getBiome().getKey().getKey();
        var kinds = new ArrayList<>(List.of("open"));
        kinds.add(biome.contains("cold") || biome.contains("frozen") ? "cold" : "warm");
        if (biome.contains("deep")) kinds.add("deep");
        if (at.getWorld().hasStorm()) kinds.add("storm");
        return kinds;
    }

    private static boolean ocean(Location at) {
        return at.getBlock().getBiome().getKey().getKey().contains("ocean");
    }

    private void arrive(Player player, Variant v, double surface) {
        SeaLife life = SeaLife.of(v.slug());
        Location at = player.getLocation();
        // Prefer the bow so travellers sail toward the encounter.
        double course = Math.toRadians(at.getYaw() + 90) + random.nextDouble(-1.1, 1.1);
        Location centre = null;
        for (int tries = 0; tries < 6 && centre == null; tries++) {
            double angle = course + tries * Math.PI / 3, range = random.nextDouble(26, 38);
            var spot = new Location(at.getWorld(), at.getX() + Math.cos(angle) * range, surface - life.depth, at.getZ() + Math.sin(angle) * range);
            if (spot.isChunkLoaded() && at.getWorld().getWorldBorder().isInside(spot) && depth(spot, surface) >= life.water) centre = spot;
        }
        if (centre == null) return;
        int count = random.nextInt(life.least, life.most + 1);
        for (int i = 0; i < count; i++) {
            var spot = centre.clone().add(random.nextDouble(-4, 4) * Math.min(1, i), 0, random.nextDouble(-4, 4) * Math.min(1, i));
            if (spot.isChunkLoaded()) guard.spawn(engine, v.id(), spot, MobTags.Origin.VARIANT);
        }
    }

    private static int depth(Location spot, double surface) {
        int depth = 0, y = (int) Math.floor(surface);
        while (depth < 24 && wet(spot.getWorld(), spot.getBlockX(), y - depth, spot.getBlockZ())) depth++;
        return depth;
    }

    /** Kelp, seagrass and coral hold water too. */
    private static boolean wet(World world, int x, int y, int z) {
        return world.getFluidData(x, y, z).getFluidType() == Fluid.WATER;
    }

    // ---------------------------------------------------------------- steering, every second tick

    private void steer() {
        for (var all = swimmers.values().iterator(); all.hasNext();) {
            Swimmer s = all.next();
            if (!s.entity.isValid()) {
                all.remove();
                continue;
            }
            if (!s.entity.hasAI()) continue; // A showcase exhibit stays put.
            s.age += 2;
            // A macaw belongs to its ship, which appears further away than wildlife does.
            boolean crew = s.life == SeaLife.PLUNDER_MACAW;
            Player near = nearest(s.entity.getLocation(), crew ? 130 : 72);
            if (near == null ? s.age > 100 : s.age > 20 * 300 && near.getLocation().distanceSquared(s.entity.getLocation()) > 40 * 40) {
                s.entity.remove();
                all.remove();
                continue;
            }
            if (near != null) move(s, near);
        }
    }

    private void move(Swimmer s, Player near) {
        LivingEntity entity = s.entity;
        SeaLife life = s.life;
        Location at = entity.getLocation();
        World world = at.getWorld();
        double surface = world.getSeaLevel() - .1;
        if (s.cooldown > 0) s.cooldown -= 2;
        if (random.nextInt(140) == 0) world.playSound(at, s.sound, SoundCategory.NEUTRAL, life.size > 2 ? 3 : 1, life.size > 2 ? .45f : 1);

        if (s.airborne) {
            fall(s, at, surface);
            return;
        }
        Hulls.Hull hull = Hulls.of(near);
        double room = entity.getWidth() / 2 + .7;
        boolean crowded = hull != null && hull.clear(at.toVector().add(s.heading.clone().multiply(7)), room + 1) != null;
        if (life.leaps() && (s.leap -= 2) <= 0 && !crowded && at.getY() > surface - life.depth - 2) {
            s.leap = 240 + random.nextInt(500);
            s.airborne = true;
            boolean huge = life.size > 2;
            entity.setVelocity(s.heading.clone().setY(0).normalize().multiply(huge ? .4 : .55).setY(huge ? 1.15 : life == SeaLife.SUNSCALE_FLYINGFISH ? .5 : .75));
            splash(at, surface, life);
            return;
        }

        Player prey = life.mood.hostile() ? prey(s, near) : null;
        if (entity instanceof Mob mob && mob.getTarget() != prey) {
            mob.setTarget(prey); // Other listeners may veto this, for example to spare weak players.
            if (prey != null && mob.getTarget() != prey) prey = null;
        }
        Vector goal;
        double speed = life.speed;
        Location person = near.getLocation();
        boolean boarding = prey != null && (life.mood == Mood.HUNT || s.strike > 0);
        if (boarding) {
            goal = prey.getLocation().add(0, life.mood == Mood.STALK ? 0 : .4, 0).toVector();
            speed *= life.mood == Mood.HUNT ? 1.25 : 1.7;
            // Nothing swims through a hull. A serpent rises at the rail and strikes over it.
            boolean over = hull != null && life.mood == Mood.STALK;
            if (over) goal = hull.beside(at.toVector(), goal, room - .4);
            s.strike -= 2;
            if (life.mood != Mood.HUNT && s.strike <= 0) s.cooldown = 60; // Missed. Climb or dive away first.
            double reach = 1.2 + entity.getWidth() / 2;
            if (entity.getBoundingBox().getCenter().distance(prey.getBoundingBox().getCenter()) < reach + 1
                    || over && at.toVector().distance(goal) < 1.8 && at.distance(prey.getLocation()) < reach + 5) {
                bite(s, prey);
                s.strike = 0;
            }
        } else {
            if (prey != null && s.cooldown <= 0) {
                if (life.mood == Mood.STALK && at.distance(prey.getLocation()) > 8 && random.nextBoolean()) spit(s, prey);
                else s.strike = 44;
            }
            s.angle += s.side * speed * 2 / (life.orbit + (hull == null ? 0 : hull.length()));
            double wobble = life.orbit * (1 + .25 * Math.sin(s.age * .013 + s.side));
            // Around a ship the lane follows the hull, so nothing cuts across the deck.
            goal = hull != null ? hull.lane(s.angle, wobble)
                    : person.toVector().add(new Vector(Math.cos(s.angle) * wobble, 0, Math.sin(s.angle) * wobble));
            goal.setY(surface - life.depth + Math.sin(s.age * .03) * Math.min(1.2, Math.abs(life.depth) * .25 + .15));
            // A creature left behind swims faster to rejoin the ship instead of cutting across it.
            if (at.distanceSquared(person) > life.orbit * life.orbit * 4) speed *= 1.6;
        }
        Vector want = goal.subtract(at.toVector());
        if (want.lengthSquared() > .01) want.normalize();
        if (life.mood != Mood.DRIFT) avoid(s, at, want, surface);
        if (hull != null && !life.mood.flies() && s.strike <= 0 && at.getY() + entity.getHeight() > hull.keel()) {
            Vector out = hull.clear(at.toVector().add(s.heading.clone().multiply(2)), room);
            if (out != null) want.multiply(.4).add(out.multiply(1.4));
        }
        s.heading = s.heading.multiply(.86).add(want.multiply(.14));
        if (s.heading.lengthSquared() < .02) s.heading = new Vector(random.nextDouble(-1, 1), 0, random.nextDouble(-1, 1));
        s.heading.normalize();
        Vector velocity = s.heading.clone().multiply(speed);
        if (!life.mood.flies() && life.mood != Mood.STALK && at.getY() + entity.getHeight() * .5 > surface && velocity.getY() > 0) velocity.setY(-.04);
        entity.setVelocity(velocity);
        face(entity, s.heading, life.mood == Mood.DRIFT ? 0 : 1);

        if (life.mood == Mood.DRIFT && s.cooldown <= 0) {
            for (Player swimmer : at.getNearbyPlayers(1.6 + entity.getWidth() / 2)) if (mortal(swimmer) && swimmer.isInWater()) bite(s, swimmer);
        }
        if (s.variant.trait().equals("fortune") && s.age % 100 < 2) {
            for (Player sailor : at.getNearbyPlayers(24))
                sailor.addPotionEffect(new PotionEffect(PotionEffectType.LUCK, 600, 0, true, false, true));
        }
        if (life.mood == Mood.HUNT && Math.abs(at.getY() - surface) < 1.6 && s.age % 6 == 0)
            world.spawnParticle(Particle.SPLASH, at.getX(), surface + .1, at.getZ(), 4, .3, .02, .3, 0);
    }

    /** Ballistic half of a leap, with the nose following the arc. */
    private void fall(Swimmer s, Location at, double surface) {
        Vector v = s.entity.getVelocity();
        v.setY(v.getY() - .085);
        s.entity.setVelocity(v);
        if (v.lengthSquared() > .01) face(s.entity, v.clone().normalize(), 1);
        if (at.getY() < surface - .4 && v.getY() < 0 || s.entity.isOnGround()) {
            s.airborne = false;
            s.heading = v.lengthSquared() > .01 ? v.clone().normalize() : s.heading;
            splash(at, surface, s.life);
        }
    }

    private static void splash(Location at, double surface, SeaLife life) {
        double r = life.size * .7;
        at.getWorld().spawnParticle(Particle.SPLASH, at.getX(), surface + .3, at.getZ(), (int) (60 * life.size), r, .2, r, .2);
        at.getWorld().spawnParticle(Particle.BUBBLE_POP, at.getX(), surface + .2, at.getZ(), (int) (20 * life.size), r, .1, r, .05);
        at.getWorld().playSound(at, life.size > 2 ? Sound.ENTITY_PLAYER_SPLASH_HIGH_SPEED : Sound.ENTITY_DOLPHIN_SPLASH,
                SoundCategory.NEUTRAL, life.size > 2 ? 2.5f : .8f, life.size > 2 ? .6f : 1);
    }

    /** Turn away from shores and the seabed. Birds rise over obstacles. */
    private static void avoid(Swimmer s, Location at, Vector want, double surface) {
        Vector ahead = s.heading.clone().setY(0);
        if (ahead.lengthSquared() < .01) return;
        ahead.normalize();
        double look = 3 + s.entity.getWidth() * 1.5;
        var front = at.clone().add(ahead.clone().multiply(look));
        if (!front.isChunkLoaded()) return;
        if (s.life.mood.flies()) {
            if (!front.getBlock().isPassable()) want.setY(1);
            return;
        }
        front.setY(Math.min(front.getY() + .5, surface - .5));
        if (!wet(front.getWorld(), front.getBlockX(), front.getBlockY(), front.getBlockZ())) {
            Vector turn = new Vector(-ahead.getZ() * s.side, 0, ahead.getX() * s.side);
            want.multiply(.15).add(turn).subtract(ahead.multiply(.4));
        }
        if (at.clone().subtract(0, 1.2, 0).getBlock().getType().isSolid()) want.setY(Math.max(want.getY(), .5));
    }

    private static void face(LivingEntity entity, Vector way, double tilt) {
        float yaw = (float) Math.toDegrees(Math.atan2(-way.getX(), way.getZ()));
        float pitch = (float) (-Math.toDegrees(Math.asin(Math.clamp(way.getY(), -1, 1))) * tilt);
        entity.setRotation(yaw, pitch);
        entity.setBodyYaw(yaw);
    }

    private Player prey(Swimmer s, Player near) {
        if (!mortal(near) || near.getWorld().getDifficulty() == Difficulty.PEACEFUL) return null;
        double range = near.getLocation().distance(s.entity.getLocation());
        return switch (s.life.mood) {
            case HUNT -> near.isInWater() && range < 22 && s.cooldown <= 0 ? near : null;
            case STALK -> range < 24 && Math.abs(near.getLocation().getY() - near.getWorld().getSeaLevel()) < 9 ? near : null;
            case SWOOP -> range < 26 && near.getLocation().getBlock().getLightFromSky() > 10 ? near : null;
            default -> null;
        };
    }

    private void bite(Swimmer s, Player player) {
        bodies.strike(s.entity);
        var power = s.entity.getAttribute(Attribute.ATTACK_DAMAGE);
        player.damage(power == null ? 3 : power.getValue(), s.entity);
        s.cooldown = switch (s.life.mood) { case HUNT -> 34; case STALK -> 110; case SWOOP -> 130; default -> 50; };
        // Peel away after the hit.
        s.angle = Math.atan2(s.heading.getZ(), s.heading.getX());
    }

    private void spit(Swimmer s, Player player) {
        s.cooldown = 70;
        bodies.strike(s.entity);
        Location mouth = s.entity.getLocation().add(s.heading.clone().multiply(2.4)).add(0, 1.2, 0);
        Vector aim = player.getEyeLocation().toVector().subtract(mouth.toVector());
        double lift = aim.length() * .018;
        Throws.launch(s.entity, mouth, aim.normalize().multiply(1.15).setY(aim.getY() * 1.15 + lift), new ItemStack(Material.PRISMARINE_SHARD));
        mouth.getWorld().playSound(mouth, Sound.ENTITY_LLAMA_SPIT, SoundCategory.HOSTILE, 1.6f, .6f);
    }

    private static Player nearest(Location at, double range) {
        Player best = null;
        double closest = range * range;
        for (Player player : at.getWorld().getPlayers()) {
            if (player.getGameMode() == GameMode.SPECTATOR) continue;
            double d = player.getLocation().distanceSquared(at);
            if (d < closest) {
                closest = d;
                best = player;
            }
        }
        return best;
    }

    private static boolean mortal(Player player) {
        return !player.isDead() && (player.getGameMode() == GameMode.SURVIVAL || player.getGameMode() == GameMode.ADVENTURE);
    }

    void stop() {
        swimmers.values().forEach(s -> s.entity.remove());
        swimmers.clear();
    }
}
