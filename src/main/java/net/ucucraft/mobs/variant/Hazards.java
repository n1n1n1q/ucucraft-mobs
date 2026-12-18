package net.ucucraft.mobs.variant;

import org.bukkit.*;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.*;
import org.bukkit.util.Transformation;
import org.bukkit.util.Vector;
import org.joml.AxisAngle4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.*;

/** Things a move leaves in the world for a moment: flying boulders, lit bombs and spikes. All of them are displays, never blocks. */
final class Hazards {
    interface Foes { List<LivingEntity> near(Mob mob, Location at, double radius); }
    interface Blow { boolean hurt(Mob mob, LivingEntity victim, double share, Vector push); }

    private static final double GRAVITY = .045;
    private final Foes foes;
    private final Blow blow;
    private final List<Lob> lobs = new ArrayList<>();
    private final List<Spike> spikes = new ArrayList<>();
    private final Map<Projectile, String> trails = new HashMap<>();

    private static final class Lob {
        Mob owner; BlockDisplay look; Location at, mark; Vector speed; float size; boolean bomb; int fuse = -1, age;
    }
    private record Spike(Mob owner, Location at, Material matter, int rise, Set<UUID> struck, BlockDisplay[] look) {}

    Hazards(Foes foes, Blow blow) {
        this.foes = foes;
        this.blow = blow;
    }

    void trail(Projectile shot, String trait) { trails.put(shot, trait); }

    void lob(Mob owner, Location from, Location to, Material matter, float size, boolean bomb) {
        var lob = new Lob();
        int ticks = (int) Math.clamp(from.distance(to) / .62, 12, 30);
        var v = to.toVector().subtract(from.toVector());
        lob.speed = new Vector(v.getX() / ticks, v.getY() / ticks + GRAVITY * ticks / 2, v.getZ() / ticks);
        lob.owner = owner;
        lob.at = from.clone();
        lob.mark = to.clone();
        lob.size = size;
        lob.bomb = bomb;
        lob.look = display(from, matter.createBlockData());
        lob.look.setTeleportDuration(1);
        pose(lob, 0);
        lobs.add(lob);
    }

    /** A line of spikes runs out from the mob, one every other tick. */
    void spikes(Mob owner, Location from, Vector aim, Material matter, int count, int now) {
        var struck = new HashSet<UUID>();
        for (int i = 1; i <= count; i++) {
            Location at = floor(from.clone().add(aim.clone().multiply(.6 + i * 1.05)));
            if (at == null) break;
            spikes.add(new Spike(owner, at, matter, now + i * 2, struck, new BlockDisplay[1]));
        }
    }

    void omen(Location from, Vector aim, int count) {
        for (int i = 1; i <= count; i++) {
            Location at = floor(from.clone().add(aim.clone().multiply(.6 + i * 1.05)));
            if (at == null) return;
            at.getWorld().spawnParticle(Particle.BLOCK, at, 4, .25, .05, .25, .02, at.clone().subtract(0, .3, 0).getBlock().getBlockData());
        }
    }

    void tick(int now) {
        for (var all = trails.entrySet().iterator(); all.hasNext();) {
            var shot = all.next();
            if (!shot.getKey().isValid() || shot.getKey().getTicksLived() > 100) { all.remove(); continue; }
            Particle kind = switch (shot.getValue()) { case "ember" -> Particle.SMALL_FLAME; case "frost" -> Particle.SNOWFLAKE; case "spore", "root" -> Particle.ITEM_SLIME; case "hush" -> Particle.WITCH; case "dust" -> Particle.WHITE_ASH; default -> Particle.SPLASH; };
            shot.getKey().getWorld().spawnParticle(kind, shot.getKey().getLocation(), 2, .05, .05, .05, 0);
        }
        lobs.removeIf(this::fly);
        for (var all = spikes.iterator(); all.hasNext();) {
            Spike s = all.next();
            int age = now - s.rise;
            if (age < 0) continue;
            if (age == 0) rise(s);
            else if (age == 1) pose(s, true);
            else if (age == 16) pose(s, false);
            else if (age >= 20) { s.look[0].remove(); all.remove(); }
        }
    }

    private void rise(Spike s) {
        BlockData data = s.matter.createBlockData();
        s.look[0] = display(s.at, data);
        s.look[0].setInterpolationDuration(3);
        pose(s, false);
        World world = s.at.getWorld();
        world.spawnParticle(Particle.BLOCK, s.at, 12, .3, .1, .3, .1, s.matter == Material.POINTED_DRIPSTONE ? Material.DRIPSTONE_BLOCK.createBlockData() : data);
        world.playSound(s.at, data.getSoundGroup().getBreakSound(), SoundCategory.HOSTILE, 1, .8f);
        for (var v : foes.near(s.owner, s.at.clone().add(0, .5, 0), 1)) if (s.struck.add(v.getUniqueId())) blow.hurt(s.owner, v, 1.4, new Vector(0, .52, 0));
    }

    private static void pose(Spike s, boolean out) {
        boolean plant = s.matter == Material.POINTED_DRIPSTONE || s.matter == Material.AMETHYST_CLUSTER;
        float wide = plant ? 1.25f : .42f, tall = plant ? 1.7f : 1.5f, high = out ? tall : .02f;
        float turn = (float) ((s.at.getBlockX() * 31 + s.at.getBlockZ() * 17) % 7 * .25);
        var spin = new Quaternionf(new AxisAngle4f(turn, 0, 1, 0));
        var corner = spin.transform(new Vector3f(-wide / 2, 0, -wide / 2));
        s.look[0].setInterpolationDelay(0);
        s.look[0].setTransformation(new Transformation(corner.add(0, -.05f, 0), spin, new Vector3f(wide, high, wide), new Quaternionf()));
    }

    private static void pose(Lob lob, int age) {
        var spin = new Quaternionf().rotateXYZ(age * .34f, age * .12f, 0);
        var corner = spin.transform(new Vector3f(-lob.size / 2, -lob.size / 2, -lob.size / 2));
        lob.look.setInterpolationDelay(0);
        lob.look.setInterpolationDuration(1);
        lob.look.setTransformation(new Transformation(corner, spin, new Vector3f(lob.size, lob.size, lob.size), new Quaternionf()));
    }

    /** True when it is over. */
    private boolean fly(Lob lob) {
        lob.age++;
        World world = lob.at.getWorld();
        if (!lob.look.isValid()) return true;
        if (lob.fuse >= 0) {
            if (lob.fuse % 3 == 0) world.spawnParticle(Particle.SMOKE, lob.at.clone().add(0, lob.size * .6, 0), 2, .05, .05, .05, .01);
            if (lob.fuse % 5 == 0) world.playSound(lob.at, "block.note_block.hat", SoundCategory.HOSTILE, .8f, 2 - lob.fuse * .05f);
            circle(lob.at, 2.6);
            if (lob.fuse-- > 0) return false;
            burst(lob, 3.2, 2.6, lob.look.getBlock().getMaterial() == Material.COAL_BLOCK);
            return true;
        }
        if (lob.age % 2 == 0) circle(lob.mark, lob.bomb ? 1 : 1.6);
        Location next = lob.at.clone().add(lob.speed);
        lob.speed.setY(lob.speed.getY() - GRAVITY);
        boolean hit = !next.getBlock().isPassable() || lob.age > 60;
        if (!lob.bomb) for (var v : foes.near(lob.owner, next, .9)) { hit = true; break; }
        if (!hit) {
            lob.at = next;
            lob.look.teleport(next);
            pose(lob, lob.age);
            return false;
        }
        if (lob.bomb) {
            lob.fuse = 22;
            lob.at.setY(Math.floor(lob.at.getY()) + lob.size / 2);
            lob.look.teleport(lob.at);
            return false;
        }
        burst(lob, 2.1, 1.7, lob.look.getBlock().getMaterial() == Material.MAGMA_BLOCK);
        return true;
    }

    private void burst(Lob lob, double radius, double share, boolean fire) {
        World world = lob.at.getWorld();
        BlockData data = lob.look.getBlock();
        world.spawnParticle(Particle.BLOCK, lob.at, 60, .5, .4, .5, .2, data);
        if (lob.bomb) world.spawnParticle(Particle.EXPLOSION, lob.at, 3, .6, .4, .6);
        if (fire) world.spawnParticle(Particle.FLAME, lob.at, 30, .6, .3, .6, .08);
        world.playSound(lob.at, lob.bomb ? "entity.generic.explode" : "entity.iron_golem.damage", SoundCategory.HOSTILE, lob.bomb ? 1 : 1.2f, lob.bomb ? 1.2f : .6f);
        for (var v : foes.near(lob.owner, lob.at, radius)) {
            double far = v.getLocation().distance(lob.at);
            var away = v.getLocation().toVector().subtract(lob.at.toVector()).setY(0);
            if (away.lengthSquared() > .01) away.normalize();
            if (lob.owner.isValid()) blow.hurt(lob.owner, v, share * Math.max(.45, 1 - far / radius / 2), away.multiply(.5).setY(.35));
        }
        lob.look.remove();
    }

    private static void circle(Location at, double r) {
        var dust = new Particle.DustOptions(Color.fromRGB(0xe2502e), .9f);
        for (int i = 0; i < 14; i++) {
            double a = 2 * Math.PI * i / 14;
            at.getWorld().spawnParticle(Particle.DUST, at.clone().add(r * Math.cos(a), .1, r * Math.sin(a)), 1, 0, 0, 0, 0, dust);
        }
    }

    private static Location floor(Location at) {
        for (int i = 1; i >= -2; i--) {
            var b = at.clone().add(0, i, 0).getBlock();
            if (!b.isPassable() && b.getRelative(0, 1, 0).isPassable()) return new Location(at.getWorld(), at.getX(), b.getBoundingBox().getMaxY(), at.getZ());
        }
        return null;
    }

    private static BlockDisplay display(Location at, BlockData data) {
        return at.getWorld().spawn(new Location(at.getWorld(), at.getX(), at.getY(), at.getZ()), BlockDisplay.class, d -> {
            d.setBlock(data);
            d.setPersistent(false);
        });
    }

    void clear() {
        for (var lob : lobs) lob.look.remove();
        for (var s : spikes) if (s.look[0] != null) s.look[0].remove();
        lobs.clear();
        spikes.clear();
    }
}
