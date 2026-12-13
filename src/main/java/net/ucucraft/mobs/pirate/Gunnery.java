package net.ucucraft.mobs.pirate;

import org.bukkit.*;
import org.bukkit.damage.DamageSource;
import org.bukkit.damage.DamageType;
import org.bukkit.entity.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.util.RayTraceResult;
import org.bukkit.util.Transformation;
import org.bukkit.util.Vector;
import org.joml.AxisAngle4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;
import java.util.random.RandomGenerator;

/** Cannonballs. They fly a real arc, hurt ships and people, throw up water and never break a block. */
final class Gunnery {
    static final double GRAVITY = .04;

    private static final class Ball {
        final ItemDisplay view;
        final LivingEntity gunner;
        final Vector at, speed;
        final double shipDamage, bodyDamage;
        int age;

        Ball(ItemDisplay view, LivingEntity gunner, Vector at, Vector speed, double shipDamage, double bodyDamage) {
            this.view = view;
            this.gunner = gunner;
            this.at = at;
            this.speed = speed;
            this.shipDamage = shipDamage;
            this.bodyDamage = bodyDamage;
        }
    }

    private record Mark(ItemDisplay view, Vector from, Vector aim, LivingEntity gunner, boolean mortar, int start) {}
    private final List<Mark> marks = new ArrayList<>();
    final List<Arrow> arrows = new ArrayList<>();
    private int age;
    private final Vessel ship;
    private final RandomGenerator random;
    private final List<Ball> balls = new ArrayList<>();

    private final Fleet fleet;

    Gunnery(Vessel ship, Fleet fleet, RandomGenerator random) {
        this.ship = ship;
        this.fleet = fleet;
        this.random = random;
    }

    /** Launch velocity that lands on the target after a flight of the given ticks. */
    static Vector arc(Vector from, Vector to, double ticks) {
        Vector way = to.clone().subtract(from);
        // Position after n ticks of "move, then fall" is n*v - g*n*(n-1)/2.
        return new Vector(way.getX() / ticks, way.getY() / ticks + GRAVITY * (ticks - 1) / 2, way.getZ() / ticks);
    }

    void fire(Vector muzzle, Vector target, Vector drift, LivingEntity gunner, double shipDamage, double bodyDamage, double scatter) {
        double ticks = Math.max(8, muzzle.distance(target) / 1.35);
        Vector aim = target.clone().add(drift.clone().multiply(ticks))
                .add(new Vector(random.nextGaussian() * scatter, random.nextGaussian() * scatter * .35, random.nextGaussian() * scatter));
        Location at = muzzle.toLocation(ship.world);
        ItemDisplay view = ship.world.spawn(at, ItemDisplay.class, d -> {
            d.setItemStack(new ItemStack(Material.HEAVY_CORE));
            d.setTransformation(new Transformation(new Vector3f(), new AxisAngle4f(), new Vector3f(1.3f), new AxisAngle4f()));
            d.setTeleportDuration(1);
            d.setPersistent(false);
        });
        balls.add(new Ball(view, gunner, muzzle.clone(), arc(muzzle, aim, ticks), shipDamage, bodyDamage));
        Vector out = target.clone().subtract(muzzle).setY(0);
        if (out.lengthSquared() < .001) return;
        out.normalize();
        ship.world.playSound(at, Sound.ENTITY_GENERIC_EXPLODE, SoundCategory.HOSTILE, 4, 1.45f);
        ship.world.playSound(at, Sound.ENTITY_FIREWORK_ROCKET_LARGE_BLAST_FAR, SoundCategory.HOSTILE, 6, .6f);
        ship.world.spawnParticle(Particle.FLASH, at, 1, 0, 0, 0, 0, Color.fromRGB(0xFFD28A), true);
        for (int i = 0; i < 16; i++) {
            double far = random.nextDouble(.2, 2.6);
            ship.world.spawnParticle(Particle.CAMPFIRE_COSY_SMOKE, at.getX() + out.getX() * far, at.getY(), at.getZ() + out.getZ() * far, 0,
                    out.getX() + random.nextGaussian() * .3, .25, out.getZ() + random.nextGaussian() * .3, .06, null, true);
        }
        ship.world.spawnParticle(Particle.LARGE_SMOKE, at.clone().add(out), 14, .35, .25, .35, .04, null, true);
        ship.world.spawnParticle(Particle.FLAME, at.clone().add(out.clone().multiply(.4)), 12, .15, .15, .15, .08, null, true);
    }

    /** Fix the ring in world space. Moving out of it always works. */
    void mark(Quarry quarry, LivingEntity gunner, boolean mortar, Raid.Rules rules) {
        Vector from = ship.toWorld(0, mortar ? ship.plan.deck + 1 : .35, mortar ? 0 : -ship.plan.length - 2);
        Vector aim = mortar ? quarry.middle().add(quarry.velocity().multiply(36)) : from.clone();
        double top = quarry.top(aim.getX(), aim.getZ(), quarry.y + 5);
        aim.setY(Double.isNaN(top) ? ship.world.getSeaLevel() + .2 : top + .2);
        Location at = from.toLocation(ship.world);
        ItemDisplay view = ship.world.spawn(at, ItemDisplay.class, d -> {
            d.setPersistent(false);
            d.setGlowing(true);
            d.setTeleportDuration(1);
            d.setItemStack(new ItemStack(mortar ? Material.HEAVY_CORE : Material.TNT));
        });
        marks.add(new Mark(view, from, aim, gunner, mortar, age));
        ship.world.playSound(at, Sound.ENTITY_TNT_PRIMED, SoundCategory.HOSTILE, 6, .6f);
    }

    private boolean marked(Mark mark, Quarry quarry, Raid.Rules rules) {
        int elapsed = age - mark.start, flight = mark.mortar ? 64 : 100;
        Location at = mark.aim.toLocation(ship.world);
        if (quarry == null || !at.isChunkLoaded() || !mark.view.isValid()) return true;
        if (elapsed >= flight) {
            burst(quarry, mark.aim, mark.gunner, rules);
            return true;
        }
        if (mark.mortar) {
            double t = elapsed / (double) flight;
            Vector spot = mark.from.clone().multiply(1 - t).add(mark.aim.clone().multiply(t));
            Location now = spot.setY(spot.getY() + 64 * t * (1 - t)).toLocation(ship.world);
            if (!now.isChunkLoaded()) return true;
            mark.view.teleport(now);
            ship.world.spawnParticle(Particle.SMOKE, now, 3, .1, .1, .1, 0);
        }
        if (elapsed % 4 == 0) {
            double top = quarry.top(at.getX(), at.getZ(), quarry.y + 5);
            if (Double.isFinite(top)) at.setY(top + .2);
            for (int i = 0; i < 20; i++) {
                double a = i * Math.PI / 10;
                ship.world.spawnParticle(Particle.FLAME, at.getX() + 3 * Math.cos(a), at.getY(), at.getZ() + 3 * Math.sin(a),
                        1, 0, 0, 0, 0, null, true);
            }
            if (elapsed == flight - 20) ship.world.playSound(at, Sound.BLOCK_BELL_USE, SoundCategory.HOSTILE, 3, 1.6f);
        }
        return false;
    }

    void burst(Quarry q, Vector center, LivingEntity source, Raid.Rules rules) {
        Location at = center.toLocation(ship.world);
        ship.world.playSound(at, Sound.ENTITY_GENERIC_EXPLODE, SoundCategory.HOSTILE, 3, .8f);
        ship.world.spawnParticle(Particle.EXPLOSION, at, 6, 1, .5, 1, 0, null, true);
        for (Player p : at.getNearbyPlayers(6))
            if (Raid.mortal(p) && p.getLocation().toVector().subtract(center).setY(0).lengthSquared() <= 9)
                p.damage(rules.bodyDamage() * 1.25, source);
        if (q.afloat() && q.health() > q.maxHealth() * rules.spare()) {
            Vector local = q.toLocal(center);
            if (Math.abs(local.getX() - q.midX) < q.beam + 2 && Math.abs(local.getZ() - q.midZ) < q.length + 2)
                q.hit(fleet.toll(Math.max(rules.shipLeast(), q.maxHealth() * rules.shipShare() * 1.25), q.maxHealth(), Bukkit.getCurrentTick()), source);
        }
    }

    void tick(Quarry quarry, Raid.Rules rules) {
        age++;
        arrows.removeIf(a -> !a.isValid());
        marks.removeIf(m -> {
            if (!marked(m, quarry, rules)) return false;
            m.view.remove();
            return true;
        });
        balls.removeIf(ball -> {
            if (fly(ball, quarry, rules)) return false;
            ball.view.remove();
            return true;
        });
    }

    private boolean fly(Ball ball, Quarry quarry, Raid.Rules rules) {
        World world = ship.world;
        Location from = ball.at.toLocation(world);
        double step = ball.speed.length();
        if (++ball.age > 120 || !from.isChunkLoaded() || !ball.view.isValid()) return false;
        RayTraceResult hit = world.rayTrace(from, ball.speed, step, FluidCollisionMode.ALWAYS, true, .35, e ->
                e != ball.gunner && !ship.owns(e) && (e instanceof Player p ? p.getGameMode() != GameMode.SPECTATOR : Quarry.mechanism(e) != null));
        if (hit != null) {
            land(ball, hit, world, quarry, rules);
            return false;
        }
        ball.at.add(ball.speed);
        ball.speed.setY(ball.speed.getY() - GRAVITY);
        Location now = ball.at.toLocation(world);
        ball.view.teleport(now);
        if (ball.age > 1) world.spawnParticle(Particle.SMOKE, now, 3, .08, .08, .08, .01, null, true);
        return true;
    }

    private void land(Ball ball, RayTraceResult hit, World world, Quarry quarry, Raid.Rules rules) {
        Location at = hit.getHitPosition().toLocation(world);
        if (hit.getHitBlock() != null && hit.getHitBlock().isLiquid()) {
            plume(at);
            return;
        }
        world.playSound(at, Sound.ENTITY_GENERIC_EXPLODE, SoundCategory.HOSTILE, 2, 1.2f);
        world.spawnParticle(Particle.EXPLOSION, at, 2, .3, .3, .3, 0, null, true);
        world.spawnParticle(Particle.LARGE_SMOKE, at, 12, .4, .4, .4, .04, null, true);
        DamageSource source = DamageSource.builder(DamageType.MOB_PROJECTILE).withDirectEntity(ball.view)
                .withCausingEntity(ball.gunner).withDamageLocation(at).build();
        if (hit.getHitEntity() instanceof Shulker hull) {
            world.playSound(at, Sound.ITEM_SHIELD_BREAK, SoundCategory.HOSTILE, 1.6f, .55f);
            world.spawnParticle(Particle.BLOCK, at, 40, .5, .5, .5, .1, Material.OAK_PLANKS.createBlockData(), true);
            if (quarry != null && quarry.afloat() && quarry.id().equals(Quarry.mechanism(hull)) && quarry.health() > quarry.maxHealth() * rules.spare())
                Quarry.strike(hull, fleet.toll(ball.shipDamage, quarry.maxHealth(), Bukkit.getCurrentTick()), source);
        }
        for (Player player : at.getNearbyPlayers(2.6)) {
            if (!Raid.mortal(player)) continue;
            boolean direct = player.equals(hit.getHitEntity());
            player.damage(ball.bodyDamage * (direct ? 1 : .4), source);
            Vector push = player.getLocation().toVector().subtract(at.toVector()).setY(0);
            if (push.lengthSquared() < .01) push = ball.speed.clone().setY(0);
            player.setVelocity(push.normalize().multiply(direct ? .7 : .4).setY(.3));
        }
    }

    /** A column of water marks every miss, so a pilot can read where the next shot will go. */
    private static void plume(Location at) {
        World world = at.getWorld();
        for (int i = 0; i < 7; i++)
            world.spawnParticle(Particle.SPLASH, at.getX(), at.getY() + i * .5, at.getZ(), 26 - i * 3, .35 - i * .03, .2, .35 - i * .03, .1, null, true);
        world.spawnParticle(Particle.CLOUD, at.clone().add(0, .6, 0), 14, .2, .9, .2, .03, null, true);
        world.playSound(at, Sound.ENTITY_PLAYER_SPLASH_HIGH_SPEED, SoundCategory.HOSTILE, 2.4f, .7f);
    }

    void stop() {
        balls.forEach(b -> b.view.remove());
        balls.clear();
        marks.forEach(m -> m.view.remove());
        marks.clear();
        arrows.forEach(Arrow::remove);
        arrows.clear();
    }
}
