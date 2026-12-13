package net.ucucraft.mobs.pirate;

import net.kyori.adventure.bossbar.BossBar;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.minimessage.tag.resolver.Formatter;
import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.ucucraft.mobs.lang.LangManager;
import net.ucucraft.mobs.lang.Msg;
import net.ucucraft.mobs.pirate.Hand.Role;
import net.ucucraft.mobs.pirate.Hand.State;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;

import java.util.*;
import java.util.random.RandomGenerator;

/**
 * One pirate ship against one player ship: a chase, broadsides from a circle, then grapples and a fight on both decks.
 * Runs every tick on the server thread.
 */
final class Raid {
    enum Phase { CHASE, BROADSIDE, CLOSE, BOARD, PLUNDER, SINK, AWAY, OVER }

    /** Numbers from config.yml, read once when the raid starts. */
    record Rules(double shipShare, double shipLeast, double spare, double bodyDamage, int boardAfter) {}

    private static final double CRUISE = .42, CHASE = .5, CIRCLE = 24;

    final Vessel ship;
    final String kind;
    final List<Hand> hands = new ArrayList<>();
    private final Gunnery gunnery;
    private final LangManager lang;
    private final Stage stage;
    private final RandomGenerator random;
    private final Rules rules;
    private final List<ItemStack> loot;
    private final BossBar bar;
    private final Set<Player> watching = new HashSet<>();
    private final List<Grapple> lines = new ArrayList<>();
    private final List<double[]> cleats = new ArrayList<>();
    private final Set<UUID> roll = new HashSet<>();
    private final Set<Grapple> chains = new HashSet<>();
    private Inventory coffer;

    Quarry quarry;
    private Phase phase = Phase.CHASE;
    private int age, since, lonely, abandoned, volleys, calm, blocked, reload = 60, idle;
    private int side = 1, abeam;
    private final List<Runnable> queue = new ArrayList<>();
    private final List<Integer> due = new ArrayList<>();

    Raid(String kind, Vessel ship, Quarry quarry, Stage stage, LangManager lang, RandomGenerator random, Rules rules, List<ItemStack> loot) {
        this.kind = kind;
        this.ship = ship;
        this.quarry = quarry;
        this.stage = stage;
        this.lang = lang;
        this.random = random;
        this.rules = rules;
        this.loot = loot;
        gunnery = new Gunnery(ship, random);
        side = random.nextBoolean() ? 1 : -1;
        bar = BossBar.bossBar(Component.empty(), 1, BossBar.Color.RED, BossBar.Overlay.NOTCHED_10);
    }

    Phase phase() { return phase; }
    boolean over() { return phase == Phase.OVER; }

    static boolean mortal(Player player) {
        return !player.isDead() && (player.getGameMode() == GameMode.SURVIVAL || player.getGameMode() == GameMode.ADVENTURE);
    }

    private void enter(Phase next) {
        if (phase == next || phase == Phase.OVER) return;
        phase = next;
        since = 0;
    }

    Hand muster(Role role, Location at, Blueprint.Point post, boolean leader) {
        LivingEntity body = stage.enlist(role.slug, at);
        if (!(body instanceof Mob mob)) return null;
        mob.setPersistent(false);
        mob.setRemoveWhenFarAway(false);
        if (role != Role.MACAW) {
            mob.setAware(false);
            mob.setGravity(post == null);
            mob.setCollidable(false);
        }
        mob.setCanPickupItems(false);
        var hand = new Hand(mob, role, post, leader);
        if (post == null) hand.state = State.WATER;
        hands.add(hand);
        roll.add(mob.getUniqueId());
        return hand;
    }

    // ---------------------------------------------------------------- the tick

    void tick() {
        age++;
        since++;
        if (!ship.intact()) {
            finish();
            return;
        }
        if (quarry != null && phase != Phase.PLUNDER && phase != Phase.SINK) {
            if (quarry.afloat()) quarry.update();
            else lost();
        }
        audience();
        if (watching.isEmpty() ? ++lonely > 200 : (lonely = 0) > 0) {
            finish();
            return;
        }
        for (int i = due.size() - 1; i >= 0; i--) {
            if (due.get(i) > age) continue;
            due.remove(i);
            queue.remove(i).run();
        }
        navigate();
        if (phase == Phase.OVER) return;
        for (Hand hand : new ArrayList<>(hands)) act(hand);
        gunnery.tick();
        lash();
        roll();
        if (age % 10 == 0) banner();
    }

    private void later(int ticks, Runnable job) {
        queue.add(job);
        due.add(age + ticks);
    }

    private void audience() {
        if (age % 10 != 1) return;
        var near = new HashSet<Player>();
        for (Player player : ship.world.getPlayers())
            if (player.getLocation().toVector().distanceSquared(new Vector(ship.x, ship.y, ship.z)) < 120 * 120) near.add(player);
        for (Player gone : watching) if (!near.contains(gone)) gone.hideBossBar(bar);
        for (Player fresh : near) if (!watching.contains(fresh)) fresh.showBossBar(bar);
        watching.clear();
        watching.addAll(near);
    }

    private void banner() {
        boolean won = phase == Phase.PLUNDER;
        bar.name(won ? lang.render(Msg.PIRATES_BAR_PLUNDER, Placeholder.component("ship", name()), Formatter.number("seconds", Math.max(0, (PLUNDER_TIME - since) / 20)))
                : lang.render(Msg.PIRATES_BAR, Placeholder.component("ship", name()), Formatter.number("crew", hands.stream().filter(h -> h.role != Role.MACAW).count())));
        bar.progress((float) Math.clamp(won ? 1 - since / (double) PLUNDER_TIME : ship.health / ship.maxHealth, 0, 1));
        bar.color(won ? BossBar.Color.YELLOW : BossBar.Color.RED);
    }

    Component name() { return lang.render(kind.equals("brig") ? Msg.PIRATES_BRIG : Msg.PIRATES_SLOOP); }

    private void tell(Msg message, net.kyori.adventure.text.minimessage.tag.resolver.TagResolver... with) {
        for (Player player : watching) lang.send(player, message, with);
    }

    // ---------------------------------------------------------------- sailing

    private static final int PLUNDER_TIME = 2400;

    private void navigate() {
        List<Player> guests = guests();
        switch (phase) {
            case CHASE -> {
                if (quarry == null) { enter(Phase.AWAY); return; }
                Vector ahead = quarry.middle().add(quarry.velocity().multiply(30));
                double far = flat(quarry.middle()).length();
                steer(toward(ahead), guests.isEmpty() ? CRUISE : 0);
                if (far < CIRCLE + 8) {
                    enter(Phase.BROADSIDE);
                    ship.world.playSound(at(), Sound.ITEM_GOAT_HORN_SOUND_2, SoundCategory.HOSTILE, 8, .7f);
                }
                if (far > 130 && since > 100) escaped();
                deserted();
            }
            case BROADSIDE -> {
                if (quarry == null) { enter(Phase.AWAY); return; }
                Vector way = flat(quarry.middle());
                double far = way.length(), inward = Math.clamp((far - CIRCLE) * 4, -45, 70);
                double pace = Math.min(CRUISE, .2 + quarry.velocity().length() * .8);
                steer(toward(quarry.middle()) + side * (90 - inward), guests.isEmpty() ? pace : 0);
                calm = quarry.velocity().lengthSquared() < .004 ? calm + 1 : 0;
                if (--reload <= 0 && far < 44) broadside();
                boolean battered = quarry.health() < quarry.maxHealth() * rules.spare;
                if (volleys >= rules.boardAfter || battered || calm > 160 && volleys > 0) {
                    enter(Phase.CLOSE);
                    abeam = 0;
                }
                if (far > 90) enter(Phase.CHASE);
                deserted();
            }
            case CLOSE, BOARD -> alongside(guests);
            case PLUNDER -> {
                steer(ship.yaw, 0);
                if (coffer != null && !coffer.getViewers().isEmpty()) since = Math.min(since, PLUNDER_TIME - 100);
                idle = near(40).isEmpty() ? idle + 1 : 0;
                if (since > PLUNDER_TIME || idle > 300) founder();
            }
            case SINK -> sink();
            case AWAY -> {
                Player last = nearest(at().toVector(), 200);
                double course = last == null ? ship.yaw : toward(last.getLocation().toVector()) + 180;
                steer(course, CRUISE);
                if (since > 700 || near(96).isEmpty()) finish();
            }
            default -> { }
        }
    }

    /** Turn towards a heading and make way, but never into a shore or a seabed. */
    private void steer(double heading, double pace) {
        ship.speed += Math.clamp(pace - ship.speed, -.014, .008);
        double rate = .3 + 1.9 * Math.min(1, ship.speed / .25);
        float yaw = Platform.wrap(ship.yaw + Math.clamp(Platform.wrap(heading - ship.yaw), -rate, rate));
        Vector bow = Platform.heading(yaw);
        double nx = ship.x + bow.getX() * ship.speed, nz = ship.z + bow.getZ() * ship.speed;
        boolean open = ship.clear(nx, nz, yaw);
        if (open && ship.speed > .1 && age % 5 == 0 && !ship.clear(nx + bow.getX() * 9, nz + bow.getZ() * 9, yaw) && blocked++ % 8 == 0) side = -side;
        if (open) {
            blocked = Math.max(0, blocked - 1);
            ship.sail(nx, ship.y, nz, yaw);
            return;
        }
        // Back off the way it came and try the other tack.
        ship.speed = Math.max(-.08, ship.speed - .03);
        if (blocked++ == 0) side = -side;
        Vector back = ship.bow();
        double bx = ship.x - back.getX() * .08, bz = ship.z - back.getZ() * .08;
        if (ship.clear(bx, bz, ship.yaw)) ship.sail(bx, ship.y, bz, ship.yaw);
        else ship.still();
        if (blocked > 400) finish();
    }

    /** Come up beside the other ship, match its heading and hold there. */
    private void alongside(List<Player> guests) {
        if (quarry == null) { enter(Phase.AWAY); return; }
        if (abeam == 0) abeam = quarry.toLocal(at().toVector()).getX() - quarry.midX >= 0 ? 1 : -1;
        Vector berth = quarry.toWorld(quarry.midX + abeam * (quarry.beam + ship.plan.beam + .9), 0, quarry.midZ);
        Vector way = flat(berth);
        double far = way.length();
        double heading = Math.abs(Platform.wrap(quarry.yaw - ship.yaw)) <= 90 ? quarry.yaw : quarry.yaw + 180;
        if (phase == Phase.CLOSE && far > 13) {
            // Sail for a point off the beam so the last leg never runs through the hull.
            Vector wide = quarry.toWorld(quarry.midX + abeam * (quarry.beam + ship.plan.beam + Math.min(9, far * .35)), 0, quarry.midZ);
            steer(toward(wide.add(quarry.velocity().multiply(20))), guests.isEmpty() ? Math.min(CHASE, quarry.velocity().length() + .08 + far * .012) : 0);
        } else {
            // Keep pace with the other hull and close what is left of the gap.
            double reach = Math.min(far, phase == Phase.BOARD ? .34 : .05 + far * .016);
            Vector step = far < .02 ? new Vector() : way.clone().multiply(reach / far);
            Vector drift = quarry.velocity().setY(0);
            if (drift.length() > CHASE) drift.multiply(CHASE / drift.length());
            step.add(drift);
            float yaw = Platform.wrap(ship.yaw + Math.clamp(Platform.wrap(heading - ship.yaw), -1.8, 1.8));
            ship.speed = 0;
            double nx = ship.x + step.getX(), nz = ship.z + step.getZ();
            if ((far > .04 || drift.lengthSquared() > 1e-5 || Math.abs(Platform.wrap(heading - ship.yaw)) > .2) && ship.clear(nx, nz, yaw)) ship.sail(nx, ship.y, nz, yaw);
            else ship.still();
        }
        if (phase == Phase.CLOSE) {
            if (far < 4.5 && Math.abs(Platform.wrap(heading - ship.yaw)) < 25) grapple();
            else if (since > 700) {
                volleys = 0;
                enter(Phase.BROADSIDE);
            }
            return;
        }
        quarry.drag(.86);
        if (far > 10) {
            unlash();
            tell(Msg.PIRATES_SNAPPED);
            ship.world.playSound(at(), Sound.ITEM_LEAD_BREAK, SoundCategory.HOSTILE, 3, .6f);
            volleys = 0;
            enter(Phase.CHASE);
            return;
        }
        if (since % 16 == 0) {
            hands.stream().filter(h -> h.state == State.POST && h.role.boards && !h.leader).findFirst().ifPresent(h -> {
                Player prey = prey(h);
                if (prey != null) leap(h, quarry, prey.getLocation().toVector());
            });
        }
        boolean cleared = hands.stream().noneMatch(h -> h.role.boards && !h.leader);
        idle = cleared && guests.isEmpty() ? idle + 1 : 0;
        if (idle == 120) tell(Msg.PIRATES_TAUNT);
        // Nobody came. The leader crosses instead.
        if (idle > 560) hands.stream().filter(h -> h.leader && h.state == State.POST).findFirst().ifPresent(h -> {
            Player prey = prey(h);
            if (prey != null) leap(h, quarry, prey.getLocation().toVector());
        });
        deserted();
    }

    private void deserted() {
        if (quarry == null) return;
        boolean empty = quarry.crew().stream().noneMatch(Raid::mortal) && guests().isEmpty();
        abandoned = empty ? abandoned + 1 : 0;
        if (abandoned > 500) {
            unlash();
            enter(Phase.AWAY);
            tell(Msg.PIRATES_GONE);
        }
    }

    private void escaped() {
        tell(Msg.PIRATES_GONE);
        finish();
    }

    private void lost() {
        quarry = null;
        unlash();
        if (phase != Phase.PLUNDER && phase != Phase.SINK) {
            enter(Phase.AWAY);
            tell(Msg.PIRATES_GONE);
        }
    }

    // ---------------------------------------------------------------- guns

    private void broadside() {
        List<Hand> gunners = hands.stream().filter(h -> h.role == Role.GUNNER && h.state == State.POST).toList();
        Vector there = ship.toLocal(quarry.middle());
        if (gunners.isEmpty() || Math.abs(there.getZ()) > 11 || Math.abs(there.getX()) < 6) {
            reload = 10;
            return;
        }
        reload = 110 + random.nextInt(30);
        volleys++;
        int shot = 0;
        for (Blueprint.Point gun : ship.plan.guns) {
            if (gun.x() * there.getX() < 0) continue;
            Hand gunner = gunners.get(shot % gunners.size());
            int wait = shot++ * 9;
            later(wait, () -> fuse(gun, gunner));
        }
    }

    /** One second of burning match, then the shot. */
    private void fuse(Blueprint.Point gun, Hand gunner) {
        if (phase != Phase.BROADSIDE && phase != Phase.CLOSE) return;
        Location breech = ship.at(new Blueprint.Point(gun.x() * .38, gun.y() + .5, gun.z()));
        ship.world.playSound(breech, Sound.ENTITY_TNT_PRIMED, SoundCategory.HOSTILE, 3, 1.1f);
        if (gunner.alive()) stage.play(gunner.mob, "shoot");
        for (int i = 0; i < 20; i += 2) later(i, () -> {
            Location now = ship.at(new Blueprint.Point(gun.x() * .38, gun.y() + .5, gun.z()));
            ship.world.spawnParticle(Particle.SMALL_FLAME, now, 2, .05, .05, .05, .01, null, true);
            ship.world.spawnParticle(Particle.SMOKE, now, 4, .06, .1, .06, .02, null, true);
        });
        later(20, () -> {
            if (quarry == null || !gunner.alive() || phase != Phase.BROADSIDE && phase != Phase.CLOSE) return;
            Vector muzzle = ship.toWorld(gun.x(), gun.y(), gun.z());
            boolean spare = quarry.health() < quarry.maxHealth() * rules.spare;
            double harm = Math.max(rules.shipLeast, quarry.maxHealth() * rules.shipShare);
            // Shots at a beaten ship go wide: they want the cargo above water.
            Vector aim = quarry.middle().add(new Vector(0, spare ? -2.5 : 1.1, 0));
            gunnery.fire(muzzle, aim, quarry.velocity(), gunner.mob, spare ? rules.shipLeast : harm, rules.bodyDamage, spare ? 4 : 1.5);
        });
    }

    // ---------------------------------------------------------------- boarding

    private void grapple() {
        enter(Phase.BOARD);
        idle = 0;
        for (double along : new double[]{-.5, .1, .6}) {
            double z = along * Math.min(ship.plan.length, quarry.length + 2);
            double near = Math.signum(ship.toLocal(quarry.middle()).getX());
            Vector rail = ship.toWorld(near * ship.plan.beam, ship.plan.deck + .9, z);
            lines.add(new Grapple(ship.world, rail));
            cleats.add(new double[]{near * ship.plan.beam, ship.plan.deck + .9, z, 0});
            ship.world.playSound(rail.toLocation(ship.world), Sound.ENTITY_FISHING_BOBBER_THROW, SoundCategory.HOSTILE, 2, .6f);
        }
        later(8, () -> ship.world.playSound(at(), Sound.BLOCK_CHAIN_PLACE, SoundCategory.HOSTILE, 4, .6f));
        ship.world.playSound(at(), Sound.ITEM_GOAT_HORN_SOUND_7, SoundCategory.HOSTILE, 8, .8f);
        tell(Msg.PIRATES_BOARDING);
    }

    private void lash() {
        if (quarry == null) return;
        for (int i = 0; i < lines.size(); i++) {
            double[] cleat = cleats.get(i);
            cleat[3] = Math.min(1, cleat[3] + .1);
            Vector from = ship.toWorld(cleat[0], cleat[1], cleat[2]);
            // The hook lands on the far half of the deck, so the line stays taut across the gap.
            Vector there = quarry.toLocal(from);
            double z = Math.clamp(there.getZ(), quarry.midZ - quarry.length + 1, quarry.midZ + quarry.length - 1);
            Vector to = null;
            // Bows taper. Work back towards the pirates until there is something to bite.
            for (double across = -.35; across <= .9 && to == null; across += .25) {
                Vector spot = quarry.toWorld(quarry.midX + abeam * quarry.beam * across, 0, z);
                double top = quarry.top(spot.getX(), spot.getZ(), spot.getY() + 6);
                if (!Double.isNaN(top)) to = spot.setY(top + .1);
            }
            if (to == null) to = quarry.middle().add(new Vector(0, 1.6, 0));
            lines.get(i).span(from, from.clone().add(to.subtract(from).multiply(cleat[3])));
        }
    }

    private void unlash() {
        lines.forEach(Grapple::remove);
        lines.clear();
        cleats.clear();
    }

    private void leap(Hand hand, Platform toward, Vector beside) {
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

    private void act(Hand h) {
        if (!h.alive()) {
            hands.remove(h);
            if (h.leader && phase != Phase.SINK && h.mob.isDead()) victory();
            return;
        }
        if (h.role == Role.MACAW) return;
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
        Player prey = nearest(spot, 56);
        boolean hot = phase != Phase.CHASE && prey != null;
        if (h.mob.isAggressive() != hot) h.mob.setAggressive(hot);
        if (ship.moved() || age % 20 == 0) move(h, spot, prey == null ? null : prey.getLocation().toVector());
        else if (prey != null && age % 2 == 0) look(h.mob, prey.getEyeLocation().toVector());
        if (prey == null) return;
        double far = prey.getLocation().toVector().distance(spot);
        if (h.role == Role.MARKSMAN) {
            if (hot && h.cooldown <= 0 && far < 44 && mortal(prey)) shoot(h, prey);
            return;
        }
        if (h.role == Role.HERMIT && hot && h.cooldown <= 0 && far > 5 && far < 40 && mortal(prey)) {
            h.cooldown = 130 + random.nextInt(50);
            stage.play(h.mob, "shoot");
            Vector muzzle = h.mob.getLocation().toVector().add(new Vector(0, 1.1, 0)).add(h.mob.getLocation().getDirection().setY(0).normalize().multiply(.9));
            gunnery.fire(muzzle, prey.getLocation().toVector().add(new Vector(0, .9, 0)), new Vector(), h.mob, rules.shipLeast, rules.bodyDamage * .7, .9);
            return;
        }
        if (far < 9 && mortal(prey) && ship.holds(prey.getLocation().toVector())) stand(h, ship);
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
        double far = from.distance(to), ticks = far / 1.9;
        Vector aim = to.add(prey.getVelocity().setY(0).multiply(ticks)).subtract(from).multiply(1 / ticks);
        aim.setY(aim.getY() + .05 * ticks / 2).add(new Vector(random.nextGaussian(), random.nextGaussian(), random.nextGaussian()).multiply(.035));
        ship.world.spawn(h.mob.getEyeLocation(), Arrow.class, arrow -> {
            arrow.setShooter(h.mob);
            arrow.setVelocity(aim);
            arrow.setDamage(1.6);
            arrow.setPickupStatus(AbstractArrow.PickupStatus.DISALLOWED);
            arrow.setPersistent(false);
            arrow.addScoreboardTag(Pirates.SHOT);
        });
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
        h.ground = ship.holds(feet) ? ship : quarry != null && quarry.holds(feet) ? quarry : null;
        if (h.ground != null && h.ground.moved()) {
            Vector moved = h.ground.carry(feet);
            Vector v = h.mob.getVelocity();
            h.mob.teleport(moved.toLocation(ship.world, h.mob.getYaw(), h.mob.getPitch()));
            h.mob.setVelocity(v);
            stage.carried(h.mob, moved.getX() - feet.getX(), moved.getZ() - feet.getZ());
            feet = moved;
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
            Platform deck = quarry != null && quarry.holds(there) ? quarry : ship.holds(there) ? ship : null;
            if (deck != null && far < 16 && (!h.leader || deck == ship || idle > 560 || h.ground == quarry)) {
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
        if (quarry != null) {
            double other = quarry.top(at.getX(), at.getZ(), below);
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
            later(11, () -> {
                if (!h.alive() || !mortal(prey) || prey.getWorld() != world || prey.getLocation().distance(h.mob.getLocation()) > 14 || !h.mob.hasLineOfSight(prey)) return;
                Vector hand = h.mob.getEyeLocation().toVector();
                var chain = new Grapple(world, hand);
                chain.span(hand, prey.getLocation().toVector().add(new Vector(0, 1, 0)));
                chains.add(chain);
                later(7, () -> {
                    chain.remove();
                    chains.remove(chain);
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
        long risen = hands.stream().filter(other -> other.role == Role.KEELHAULED).count();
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
                later(14 + i * 8, () -> muster(Role.KEELHAULED, rail.toLocation(world), null, false));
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
        if (h.leaving || phase == Phase.AWAY || phase == Phase.SINK && !h.leader) {
            if (h.wet > 45) {
                ship.world.spawnParticle(Particle.BUBBLE_POP, at.clone().add(0, 1, 0), 24, .4, .4, .4, .04);
                h.mob.remove();
                hands.remove(h);
            }
            return;
        }
        if (h.wet < 34) return;
        Player prey = prey(h);
        Vector there = prey == null ? null : prey.getLocation().toVector();
        if (there != null && quarry != null && quarry.holds(there) && !h.leader) leap(h, quarry, there);
        else if (there != null && ship.holds(there)) leap(h, ship, there);
        else if (h.post != null && phase != Phase.SINK) home(h);
        else if (h.wet > 500) {
            h.mob.remove();
            hands.remove(h);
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

    // ---------------------------------------------------------------- endings

    private void victory() {
        tell(Msg.PIRATES_BEATEN, Placeholder.component("ship", name()));
        ship.world.playSound(at(), Sound.UI_TOAST_CHALLENGE_COMPLETE, SoundCategory.HOSTILE, 4, 1);
        ship.speed = 0;
        idle = 0;
        unlash();
        enter(Phase.PLUNDER);
        // The rest lose heart and go over the side.
        int wait = 10;
        for (Hand h : hands) {
            if (h.role == Role.MACAW) {
                h.mob.remove();
                continue;
            }
            h.leaving = true;
            later(wait, () -> overboard(h));
            wait += 7;
        }
    }

    private void overboard(Hand h) {
        if (!h.alive() || h.state == State.WATER) return;
        Platform deck = h.ground == null ? ship : h.ground;
        Vector spot = deck.toLocal(h.mob.getLocation().toVector());
        double edge = deck == ship ? ship.plan.beam + 2 : quarry.beam + 2;
        h.state = State.LEAP;
        h.toward = deck;
        h.landing = new Vector(Math.signum(spot.getX() + .01) * edge, -.8, spot.getZ());
        h.from = h.mob.getLocation().toVector();
        h.air = 0;
        h.flight = 16;
        h.mob.setGravity(false);
        stage.hold(h.mob, "leap", true);
    }

    /** Damage from a player's guns. */
    void hull(double amount, Location at) {
        if (phase == Phase.SINK || phase == Phase.OVER || amount <= 0) return;
        ship.health -= amount;
        ship.world.playSound(at, Sound.ENTITY_ZOMBIE_ATTACK_WOODEN_DOOR, SoundCategory.HOSTILE, 1.4f, .7f);
        ship.world.spawnParticle(Particle.BLOCK, at, (int) Math.min(40, 8 + amount * 3), .4, .4, .4, .1, Material.DARK_OAK_PLANKS.createBlockData(), true);
        if (ship.health <= 0) founder();
    }

    private void founder() {
        boolean fought = phase != Phase.PLUNDER;
        unlash();
        if (fought) {
            tell(Msg.PIRATES_SUNK, Placeholder.component("ship", name()));
            ship.world.playSound(at(), Sound.ENTITY_GENERIC_EXPLODE, SoundCategory.HOSTILE, 6, .6f);
            ship.world.spawnParticle(Particle.EXPLOSION, at().add(0, 1.5, 0), 14, 2.4, 1, 5, 0, null, true);
            // Half of the hoard floats free. The rest goes down with her.
            for (int i = 0; i < loot.size(); i++) {
                if (i % 2 == 1) continue;
                ItemStack item = loot.get(i);
                Vector spot = ship.toWorld(random.nextDouble(-4, 4), .6, random.nextDouble(-7, 7));
                later(50 + i * 4, () -> ship.world.dropItem(spot.toLocation(ship.world), item, drop -> {
                    drop.setGlowing(true);
                    drop.setUnlimitedLifetime(false);
                }));
            }
        }
        for (Hand h : hands) if (h.role == Role.MACAW) h.mob.remove();
        if (coffer != null) new ArrayList<>(coffer.getViewers()).forEach(HumanEntity::closeInventory);
        enter(Phase.SINK);
    }

    private void sink() {
        double fall = Math.min(.055, since * .0007);
        ship.sail(ship.x, ship.y - fall, ship.z, ship.yaw);
        if (since % 3 == 0) {
            for (int i = 0; i < 5; i++) {
                Vector spot = ship.toWorld(random.nextDouble(-4, 4), 0, random.nextDouble(-9, 9));
                Location at = new Location(ship.world, spot.getX(), ship.world.getSeaLevel() - .1, spot.getZ());
                ship.world.spawnParticle(Particle.BUBBLE_POP, at, 10, .5, .1, .5, .05, null, true);
                ship.world.spawnParticle(Particle.CLOUD, at, 2, .4, .1, .4, .02, null, true);
            }
        }
        if (since % 24 == 5) ship.world.playSound(at(), Sound.BLOCK_WOODEN_DOOR_OPEN, SoundCategory.HOSTILE, 4, .45f);
        if (since == 30) for (Hand h : new ArrayList<>(hands)) {
            h.leaving = true;
            overboard(h);
        }
        if (since > 330) finish();
    }

    /** Open the hoard, or explain why it stays shut. */
    void open(Player player) {
        if (phase != Phase.PLUNDER) {
            if (phase != Phase.SINK) lang.send(player, Msg.PIRATES_LOCKED);
            return;
        }
        if (coffer == null) {
            coffer = Bukkit.createInventory(null, 27, lang.render(Msg.PIRATES_COFFER));
            var slots = new ArrayList<Integer>();
            for (int i = 0; i < 27; i++) slots.add(i);
            Collections.shuffle(slots, new Random(random.nextLong()));
            for (int i = 0; i < Math.min(27, loot.size()); i++) coffer.setItem(slots.get(i), loot.get(i));
        }
        ship.world.playSound(player.getLocation(), Sound.BLOCK_CHEST_OPEN, SoundCategory.BLOCKS, 1, .9f);
        player.openInventory(coffer);
    }

    /** True for anyone who ever served on this ship, the dead included. */
    boolean crewed(Entity entity) { return roll.contains(entity.getUniqueId()); }
    boolean holds(Entity entity) { return hands.stream().anyMatch(h -> h.mob.equals(entity)); }

    void finish() {
        if (phase == Phase.OVER) return;
        phase = Phase.OVER;
        if (coffer != null) new ArrayList<>(coffer.getViewers()).forEach(HumanEntity::closeInventory);
        watching.forEach(p -> p.hideBossBar(bar));
        watching.clear();
        unlash();
        gunnery.stop();
        for (Hand h : hands) h.mob.remove();
        hands.clear();
        chains.forEach(Grapple::remove);
        queue.clear();
        due.clear();
        ship.destroy();
    }

    // ---------------------------------------------------------------- small things

    private void roll() {
        if (age % 4 != 0 || ship.speed < .08) return;
        Vector bow = ship.toWorld(0, .1, ship.plan.length);
        ship.world.spawnParticle(Particle.SPLASH, bow.toLocation(ship.world), 12, .7, .1, .7, .1, null, true);
        for (int s = -1; s <= 1; s += 2)
            ship.world.spawnParticle(Particle.CLOUD, ship.toWorld(s * ship.plan.beam, .1, -ship.plan.length + 1.5).toLocation(ship.world), 1, .2, 0, .2, .01, null, true);
    }

    private Location at() { return new Location(ship.world, ship.x, ship.y, ship.z); }
    private Vector flat(Vector to) { return to.clone().subtract(new Vector(ship.x, ship.y, ship.z)).setY(0); }
    private static double flatDistance(Vector a, Vector b) { return Math.hypot(a.getX() - b.getX(), a.getZ() - b.getZ()); }
    private double toward(Vector point) { return Math.toDegrees(Math.atan2(-(point.getX() - ship.x), point.getZ() - ship.z)); }

    /** Players standing on the pirates' own deck. */
    private List<Player> guests() {
        var found = new ArrayList<Player>();
        for (Player player : watching) {
            Vector feet = player.getLocation().toVector(), local = ship.toLocal(feet);
            if (mortal(player) && Math.abs(local.getX()) < ship.plan.beam + .5 && Math.abs(local.getZ()) < ship.plan.length + 1
                    && local.getY() > ship.plan.deck - .6 && ship.holds(feet)) found.add(player);
        }
        return found;
    }

    private List<Player> near(double range) {
        return watching.stream().filter(p -> p.getLocation().toVector().distanceSquared(at().toVector()) < range * range).toList();
    }

    private Player nearest(Vector at, double range) {
        Player best = null;
        double closest = range * range;
        for (Player player : watching) {
            if (player.getGameMode() == GameMode.SPECTATOR || player.isDead()) continue;
            double far = player.getLocation().toVector().distanceSquared(at) * (mortal(player) ? 1 : 4);
            if (far < closest) {
                closest = far;
                best = player;
            }
        }
        return best;
    }

    private Player prey(Hand h) {
        Player found = nearest(h.mob.getLocation().toVector(), 30);
        return found != null && mortal(found) ? found : null;
    }
}
