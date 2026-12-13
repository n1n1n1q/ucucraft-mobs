package net.ucucraft.mobs.pirate;

import net.ucucraft.mobs.pirate.Hand.Role;
import net.ucucraft.mobs.pirate.Hand.State;
import net.ucucraft.mobs.pirate.Raid.Phase;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;

import java.util.random.RandomGenerator;

import static net.ucucraft.mobs.pirate.Raid.mortal;

/** Vanilla pathfinding cannot see either moving deck, so hands pick their own footing and landing spots. */
final class Crew {
    private final Raid raid;
    private final Vessel ship;
    private final Stage stage;
    private final RandomGenerator random;

    Crew(Raid raid, Stage stage, RandomGenerator random) {
        this.raid = raid;
        ship = raid.ship;
        this.stage = stage;
        this.random = random;
    }

    private static double flatDistance(Vector a, Vector b) { return Math.hypot(a.getX() - b.getX(), a.getZ() - b.getZ()); }
    void relieve() {
        if (raid.phase() != Phase.BROADSIDE && raid.phase() != Phase.CHASE) return;
        for (Blueprint.Point post : ship.plan.post("gunner")) {
            if (raid.hands.stream().anyMatch(h -> h.gunner && h.post == post)) continue;
            for (Hand h : raid.hands) if (h.state == State.POST && !h.leader && !h.gunner && h.role.boards && h.role != Role.MONKEY && h.role != Role.RAT) {
                h.gunner = true;
                h.post = post;
                home(h);
                break;
            }
        }
    }

    void leap(Hand hand, Platform toward, Vector beside) {
        Vector spot = landing(toward, beside);
        if (spot == null) return;
        hand.state = State.LEAP;
        hand.toward = toward;
        hand.landing = toward.toLocal(spot);
        hand.from = hand.mob.getLocation().toVector();
        hand.air = 0;
        hand.flight = (int) Math.clamp(hand.from.distance(spot) * 2.1, 12, 30);
        hand.mob.setGravity(false);
        stage.hold(hand.mob, "leap", true);
        ship.world.playSound(hand.mob.getLocation(), hand.role == Role.RAT ? Sound.ENTITY_SILVERFISH_AMBIENT : Sound.ENTITY_PILLAGER_CELEBRATE, SoundCategory.HOSTILE, 1.6f, .75f);
    }

    /** A clear patch of deck beside someone, level with their feet. */
    private Vector landing(Platform deck, Vector beside) {
        for (int tries = 0; tries < 14; tries++) {
            double turn = random.nextDouble(2 * Math.PI), far = random.nextDouble(1, 3.4);
            double px = beside.getX() + Math.cos(turn) * far, pz = beside.getZ() + Math.sin(turn) * far;
            double top = deck.top(px, pz, beside.getY() + 1.4);
            // Level with the target first. Crates, masts and rails only when there is nothing better.
            if (Math.abs(top - beside.getY()) < (tries < 9 ? .6 : 1.8)) return new Vector(px, top, pz);
        }
        Vector best = null;
        for (BoundingBox box : deck.boxes()) {
            Vector top = box.getCenter().setY(box.getMaxY());
            if (top.getY() < beside.getY() + 2 && (best == null || top.distanceSquared(beside) < best.distanceSquared(beside))) best = top;
        }
        return best;
    }

    // ---------------------------------------------------------------- one sailor

    void act(Hand h) {
        if (!h.alive()) {
            raid.hands.remove(h);
            if (h.leader) raid.checkLeader();
            return;
        }
        if (h.role == Role.MACAW || !raid.fighting()) return;
        if (h.cover > 0) h.cover--;
        if (h.cooldown > 0) h.cooldown--;
        if (h.special > 0) h.special--;
        switch (h.state) {
            case POST -> post(h);
            case LEAP -> fly(h);
            case FIGHT -> fight(h);
            case WATER -> swim(h);
        }
    }

    private void post(Hand h) {
        Vector spot = ship.toWorld(h.post.x(), h.post.y(), h.post.z());
        if (h.cover > 0 && h.role != Role.MARKSMAN) {
            double inset = Math.min(1, (32 - h.cover) * .12);
            spot = ship.toWorld(h.post.x() * (1 - .55 * inset), h.post.y(), h.post.z() + inset * .55);
            move(h, spot, null);
            return;
        }
        Player prey = target(spot, 56);
        boolean hot = raid.phase() != Phase.CHASE && prey != null;
        if (h.mob.isAggressive() != hot) h.mob.setAggressive(hot);
        if (ship.moved() || raid.age % 20 == 0) move(h, spot, prey == null ? null : prey.getLocation().toVector());
        else if (prey != null && raid.age % 2 == 0) look(h.mob, prey.getEyeLocation().toVector());
        if (prey == null) return;
        double far = prey.getLocation().toVector().distance(spot);
        if (h.role == Role.MARKSMAN) {
            if (hot && h.cooldown <= 0 && far < 44 && mortal(prey)) shoot(h, prey);
            return;
        }
        if (h.role == Role.HERMIT && hot && raid.fleet.clearShot(raid, spot, prey.getLocation().toVector()) && h.cooldown <= 0 && far > 5 && far < 40 && mortal(prey)) {
            h.cooldown = 130 + random.nextInt(50);
            stage.play(h.mob, "shoot");
            Vector muzzle = h.mob.getLocation().toVector().add(new Vector(0, 1.1, 0)).add(h.mob.getLocation().getDirection().setY(0).normalize().multiply(.9));
            raid.gunnery.fire(muzzle, prey.getLocation().toVector().add(new Vector(0, .9, 0)), new Vector(), h.mob, raid.rules.shipLeast(), raid.rules.bodyDamage() * .7, .9);
            return;
        }
        if (far < 13 && mortal(prey) && ship.holds(prey.getLocation().toVector())) stand(h, ship);
    }

    private void stand(Hand h, Platform ground) {
        h.state = State.FIGHT;
        h.ground = ground;
        h.mob.setGravity(true);
        h.mob.setAggressive(true);
        h.cooldown = Math.max(h.cooldown, 12);
    }

    private void shoot(Hand h, Player prey) {
        if (!h.mob.hasLineOfSight(prey)) {
            h.cooldown = 10;
            return;
        }
        h.cooldown = 55 + random.nextInt(35);
        stage.play(h.mob, "shoot");
        Vector from = h.mob.getEyeLocation().toVector(), to = prey.getEyeLocation().toVector().subtract(new Vector(0, .4, 0));
        double far = from.distance(to), ticks = Math.max(1, far / 1.9);
        Vector aim = to.add(prey.getVelocity().setY(0).multiply(ticks)).subtract(from).multiply(1 / ticks);
        aim.setY(aim.getY() + .05 * ticks / 2).add(new Vector(random.nextGaussian(), random.nextGaussian(), random.nextGaussian()).multiply(.035));
        raid.gunnery.arrows.add(ship.world.spawn(h.mob.getEyeLocation(), Arrow.class, arrow -> {
            arrow.setShooter(h.mob);
            arrow.setVelocity(aim);
            arrow.setDamage(1.6);
            arrow.setPickupStatus(AbstractArrow.PickupStatus.DISALLOWED);
            arrow.setPersistent(false);
            arrow.addScoreboardTag(Pirates.SHOT);
        }));
        ship.world.playSound(h.mob.getLocation(), Sound.ENTITY_SKELETON_SHOOT, SoundCategory.HOSTILE, 2, .9f);
    }

    private void fly(Hand h) {
        double t = ++h.air / (double) h.flight;
        Vector to = h.toward.toWorld(h.landing.getX(), h.landing.getY(), h.landing.getZ());
        Vector spot = h.from.clone().add(to.clone().subtract(h.from).multiply(Math.min(1, t)));
        double rise = 1.3 + h.from.distance(to) * .16;
        spot.setY(spot.getY() + 4 * rise * t * (1 - t));
        move(h, spot, to.clone().add(to.clone().subtract(h.from)));
        if (t < 1) return;
        stage.hold(h.mob, "leap", false);
        if (h.post != null && h.toward == ship && h.landing.distanceSquared(new Vector(h.post.x(), h.post.y(), h.post.z())) < .1) {
            h.state = State.POST;
            return;
        }
        stand(h, h.toward);
        ship.world.playSound(h.mob.getLocation(), Sound.BLOCK_WOOD_FALL, SoundCategory.HOSTILE, 1.4f, .7f);
        ship.world.spawnParticle(Particle.BLOCK, spot.toLocation(ship.world), 10, .3, .05, .3, Material.SPRUCE_PLANKS.createBlockData());
    }

    private static double pace(Role role) {
        return switch (role) {
            case RAT -> .27;
            case DECKHAND -> .21;
            case MONKEY -> .19;
            case CAPTAIN -> .185;
            case BOATSWAIN -> .165;
            default -> .17;
        };
    }

    private void fight(Hand h) {
        Vector feet = h.mob.getLocation().toVector();
        if (h.mob.isInWater()) {
            h.state = State.WATER;
            h.wet = 0;
            return;
        }
        h.ground = ship.holds(feet) ? ship : raid.quarry != null && raid.quarry.holds(feet) ? raid.quarry : null;
        if (h.ground != null && h.ground.moved()) {
            Vector moved = h.ground.carry(feet);
            Vector v = h.mob.getVelocity();
            h.mob.teleport(moved.toLocation(ship.world, h.mob.getYaw(), h.mob.getPitch()));
            h.mob.setVelocity(v);
            stage.carried(h.mob, moved.getX() - feet.getX(), moved.getZ() - feet.getZ());
            feet = moved;
        }
        if (h.post != null && (h.stuck > 52 || h.ground instanceof Quarry && (ship.health < ship.maxHealth * .35 || raid.phase() == Phase.AWAY))) {
            home(h);
            return;
        }
        Player prey = prey(h);
        if (prey == null) {
            halt(h);
            if (++h.stuck > 80 && h.post != null) home(h);
            return;
        }
        Vector there = prey.getLocation().toVector(), way = there.clone().subtract(feet);
        double rise = way.getY(), far = way.setY(0).length();
        look(h.mob, prey.getEyeLocation().toVector());
        if (h.mob instanceof Creeper creeper) {
            if (creeper.isIgnited()) {
                halt(h);
                return;
            }
            if (far < 2.4 && Math.abs(rise) < 2) {
                creeper.setMaxFuseTicks(30);
                creeper.setExplosionRadius(2);
                creeper.ignite();
                return;
            }
        }
        if (h.special <= 0 && far > 3 && far < 13 && special(h, prey, feet, there)) return;
        boolean touching = h.mob.getBoundingBox().expand(.85, .5, .85).overlaps(prey.getBoundingBox());
        if (touching && h.cooldown <= 0) {
            h.cooldown = h.role == Role.RAT ? 14 : 20;
            h.mob.attack(prey);
        }
        if (far < 1.3) {
            halt(h);
            h.stuck = 0;
            return;
        }
        Vector dir = way.multiply(1 / far), next = feet.clone().add(dir.clone().multiply(.8));
        boolean footing = floor(next, feet.getY() + 1.3) > feet.getY() - 3.2;
        boolean grounded = h.mob.isOnGround();
        // A gap, a rail or another deck in the way: jump it.
        if ((!footing || Math.abs(rise) > 1.4 && far < 6 || h.stuck > 25) && grounded && h.cooldown <= 0) {
            Platform deck = raid.quarry != null && raid.quarry.holds(there) ? raid.quarry : ship.holds(there) ? ship : null;
            if (deck != null && far < 16 && (!h.leader || deck == ship || raid.idle > 560 || h.ground == raid.quarry)) {
                h.stuck = 0;
                h.cooldown = 30;
                leap(h, deck, there);
                return;
            }
        }
        if (!footing) {
            halt(h);
            h.stuck++;
            return;
        }
        double speed = pace(h.role), up = h.mob.getVelocity().getY();
        boolean step = floor(next, feet.getY() + 1.3) > feet.getY() + .45;
        if (grounded && (step || h.stuck > 4)) up = .44;
        h.mob.setVelocity(dir.multiply(speed).setY(up));
        boolean crept = h.last != null && flatDistance(h.last, feet) < speed * .3;
        h.stuck = crept ? h.stuck + 1 : Math.max(0, h.stuck - 2);
        h.last = feet;
    }

    private void halt(Hand h) { h.mob.setVelocity(new Vector(0, h.mob.getVelocity().getY(), 0)); }

    /** Highest footing under a column: either deck, or solid ground. */
    private double floor(Vector at, double below) {
        double best = ship.top(at.getX(), at.getZ(), below);
        if (raid.quarry != null) {
            double other = raid.quarry.top(at.getX(), at.getZ(), below);
            if (!(other <= best)) best = Double.isNaN(other) ? best : other;
        }
        for (int down = 0; down < 4; down++) {
            var block = ship.world.getBlockAt((int) Math.floor(at.getX()), (int) Math.floor(below) - down, (int) Math.floor(at.getZ()));
            if (block.isLiquid()) break;
            if (!block.isPassable()) {
                double top = block.getBoundingBox().getMaxY();
                return Double.isNaN(best) ? top : Math.max(best, top);
            }
        }
        return Double.isNaN(best) ? -999 : best;
    }

    private boolean special(Hand h, Player prey, Vector feet, Vector there) {
        World world = ship.world;
        if (h.role == Role.BOATSWAIN) {
            h.special = 170;
            h.cooldown = 26;
            halt(h);
            stage.play(h.mob, "shoot");
            world.playSound(h.mob.getLocation(), Sound.BLOCK_CHAIN_HIT, SoundCategory.HOSTILE, 2, .6f);
            raid.later(11, () -> {
                if (!h.alive() || !mortal(prey) || prey.getWorld() != world || prey.getLocation().distance(h.mob.getLocation()) > 14 || !h.mob.hasLineOfSight(prey)) return;
                Vector hand = h.mob.getEyeLocation().toVector();
                var chain = new Grapple(world, hand);
                chain.span(hand, prey.getLocation().toVector().add(new Vector(0, 1, 0)));
                raid.chains.add(chain);
                raid.later(7, () -> {
                    chain.remove();
                    raid.chains.remove(chain);
                });
                prey.damage(2, h.mob);
                world.playSound(prey.getLocation(), Sound.ITEM_TRIDENT_HIT, SoundCategory.HOSTILE, 1.5f, .7f);
                // A seated pilot keeps the seat. Anyone on foot is hauled in.
                if (prey.getVehicle() != null) return;
                Vector pull = h.mob.getLocation().toVector().subtract(prey.getLocation().toVector());
                prey.setVelocity(pull.setY(0).multiply(.16).setY(.42));
            });
            return true;
        }
        if (h.role != Role.CAPTAIN) return false;
        long risen = raid.hands.stream().filter(other -> other.role == Role.KEELHAULED).count();
        halt(h);
        if (risen < 3 && random.nextInt(3) > 0) {
            h.special = 240;
            h.cooldown = 24;
            stage.play(h.mob, "shoot");
            world.playSound(h.mob.getLocation(), Sound.BLOCK_BELL_USE, SoundCategory.HOSTILE, 4, .5f);
            world.playSound(h.mob.getLocation(), Sound.ENTITY_DROWNED_AMBIENT_WATER, SoundCategory.HOSTILE, 3, .6f);
            for (int i = 0; i < 2; i++) {
                double out = (i == 0 ? 1 : -1) * (ship.plan.beam + 1.6);
                Vector rail = ship.toWorld(out, -1.2, random.nextDouble(-3, 4));
                raid.later(14 + i * 8, () -> raid.muster(Role.KEELHAULED, rail.toLocation(world), null, false));
            }
        } else {
            // A rush with the blade, under ghost light.
            h.special = 130;
            h.cooldown = 8;
            Vector rush = there.clone().subtract(feet).setY(0);
            h.mob.setVelocity(rush.multiply(.22).setY(.3));
            h.from = null;
            world.playSound(h.mob.getLocation(), Sound.ITEM_TRIDENT_RIPTIDE_1, SoundCategory.HOSTILE, 2, .7f);
            world.spawnParticle(Particle.SOUL_FIRE_FLAME, h.mob.getLocation().add(0, 1, 0), 24, .4, .6, .4, .03);
        }
        return true;
    }

    private void swim(Hand h) {
        h.wet++;
        Location at = h.mob.getLocation();
        if (h.wet == 1) {
            h.mob.setGravity(false);
            ship.world.playSound(at, Sound.ENTITY_GENERIC_SPLASH, SoundCategory.HOSTILE, 1, .9f);
            ship.world.spawnParticle(Particle.SPLASH, at.clone().add(0, .5, 0), 20, .4, .2, .4, .1);
        }
        h.mob.setVelocity(new Vector(0, at.getY() < ship.y - .7 ? .09 : 0, 0));
        if (raid.phase() == Phase.AWAY && !h.leader) {
            if (h.wet > 45) {
                ship.world.spawnParticle(Particle.BUBBLE_POP, at.clone().add(0, 1, 0), 24, .4, .4, .4, .04);
                h.mob.remove();
                raid.hands.remove(h);
            }
            return;
        }
        if (h.wet < 34) return;
        Player prey = prey(h);
        Vector there = prey == null ? null : prey.getLocation().toVector();
        if (there != null && raid.quarry != null && raid.quarry.holds(there) && !h.leader) leap(h, raid.quarry, there);
        else if (there != null && ship.holds(there)) leap(h, ship, there);
        else if (h.post != null && raid.phase() != Phase.SINK) home(h);
        else if (h.wet > 500) {
            h.mob.remove();
            raid.hands.remove(h);
        }
    }

    /** Back to its station in one jump. */
    private void home(Hand h) {
        h.stuck = 0;
        h.state = State.LEAP;
        h.toward = ship;
        h.landing = new Vector(h.post.x(), h.post.y(), h.post.z());
        h.from = h.mob.getLocation().toVector();
        h.air = 0;
        h.flight = (int) Math.clamp(h.from.distance(ship.toWorld(h.post.x(), h.post.y(), h.post.z())) * 2.2, 12, 34);
        h.mob.setGravity(false);
        stage.hold(h.mob, "leap", true);
    }

    private void move(Hand h, Vector spot, Vector face) {
        Location now = h.mob.getLocation();
        float yaw = now.getYaw(), pitch = 0;
        if (face != null && flatDistance(face, spot) > .2) yaw = (float) Math.toDegrees(Math.atan2(-(face.getX() - spot.getX()), face.getZ() - spot.getZ()));
        h.mob.teleport(spot.toLocation(ship.world, yaw, pitch));
        h.mob.setBodyYaw(yaw);
        h.mob.setVelocity(new Vector());
        h.mob.setFallDistance(0);
        stage.carried(h.mob, spot.getX() - now.getX(), spot.getZ() - now.getZ());
    }

    private static void look(Mob mob, Vector at) {
        Location eye = mob.getEyeLocation();
        double dx = at.getX() - eye.getX(), dz = at.getZ() - eye.getZ(), flat = Math.hypot(dx, dz);
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
        mob.setRotation(yaw, (float) Math.clamp(-Math.toDegrees(Math.atan2(at.getY() - eye.getY(), flat)), -50, 50));
        mob.setBodyYaw(yaw);
    }

    Player prey(Hand h) { return target(h.mob.getLocation().toVector(), 30); }

    private Player target(Vector at, double range) {
        Player best = null;
        double score = Double.MAX_VALUE;
        for (Player p : raid.watching) {
            if (!p.isOnline() || !mortal(p) || p.getWorld() != ship.world) continue;
            Vector feet = p.getLocation().toVector();
            double far = at.distanceSquared(feet);
            if (far > range * range) continue;
            int rank = ship.holds(feet) ? 0 : raid.quarry != null && raid.quarry.pilot(p) ? 1 : p.getVehicle() != null || p.isHandRaised() ? 2 : 3;
            double cost = rank * range * range + far;
            if (cost < score) { best = p; score = cost; }
        }
        return best;
    }
}
