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
import org.bukkit.util.Vector;

import java.util.*;
import java.util.random.RandomGenerator;

/** Each hull in a fleet can be beaten, plundered or claimed independently. */
final class Raid {
    enum Phase { CHASE, BROADSIDE, CLOSE, BOARD, MEND, DEFEND, PLUNDER, SINK, AWAY, OVER }

    /** Numbers from config.yml, read once when the raid starts. */
    record Rules(double shipShare, double shipLeast, double spare, double bodyDamage, int boardAfter) {}

    final Fleet fleet;
    final int station;
    private final Sailing sailing;

    final Vessel ship;
    final Kind kind;
    final List<Hand> hands = new ArrayList<>();
    final Gunnery gunnery;
    private final Crew crew;
    private final LangManager lang;
    private final Stage stage;
    private final RandomGenerator random;
    final Rules rules;
    final Hoard loot;
    final Map<UUID, Integer> confirm = new HashMap<>();
    boolean claiming;
    private final BossBar bar;
    final Set<Player> watching = new HashSet<>();
    private final List<Grapple> lines = new ArrayList<>();
    private final List<double[]> cleats = new ArrayList<>();
    private final Set<UUID> roll = new HashSet<>();
    final Set<Grapple> chains = new HashSet<>();
    private Hand leader;

    Quarry quarry;
    private Phase phase = Phase.CHASE;
    int age, idle;
    private int since, lonely, abandoned, volleys, calm, ram, reload = 60;
    private int side = 1, abeam;
    /** This crew's own character, how many they were, and ticks until they try the rail again. */
    private final double spirit;
    private int strong, rest;
    /** The best speed the other ship has shown lately. */
    private double fastest;
    private boolean mended, cornered;
    /** The captain wants to leave and calls the boarders back first. */
    boolean recall;
    private final List<Runnable> queue = new ArrayList<>();
    private final List<Integer> due = new ArrayList<>();

    Raid(Kind kind, Vessel ship, Quarry quarry, Stage stage, LangManager lang, RandomGenerator random, Rules rules, Fleet fleet, Hoard loot) {
        this.kind = kind;
        this.ship = ship;
        this.quarry = quarry;
        this.stage = stage;
        this.lang = lang;
        this.random = random;
        this.rules = rules;
        this.loot = loot;
        gunnery = new Gunnery(ship, fleet, random);
        this.fleet = fleet;
        station = fleet.ships.size();
        spirit = random.nextDouble(-1, 1);
        side = station % 2 == 0 ? 1 : -1;
        sailing = new Sailing(this);
        crew = new Crew(this, stage, random);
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
        if (leader) this.leader = hand;
        roll.add(mob.getUniqueId());
        return hand;
    }

    // ---------------------------------------------------------------- the tick

    void tick() {
        age++;
        since++;
        audience();
        if (ship.intact()) checkLeader();
        if (!ship.intact()) {
            finish();
            return;
        }
        if (quarry != null && phase != Phase.PLUNDER && phase != Phase.SINK) {
            if (quarry.afloat()) quarry.update();
            else lost();
        }
        if (watching.isEmpty() ? ++lonely > 200 : (lonely = 0) > 0) {
            finish();
            return;
        }
        if (age % 10 == 1 && fighting()) {
            for (Player player : guests()) loot.party.add(player.getUniqueId());
            if (quarry != null) for (Player player : quarry.crew()) if (mortal(player)) loot.party.add(player.getUniqueId());
        }
        for (int i = due.size() - 1; i >= 0; i--) {
            if (due.get(i) > age) continue;
            due.remove(i);
            queue.remove(i).run();
        }
        navigate();
        if (age % 20 == station && fighting()) crew.relieve();
        if (phase == Phase.OVER) return;
        for (Hand hand : new ArrayList<>(hands)) crew.act(hand);
        gunnery.tick(quarry, rules);
        lash();
        roll();
        if (age % 10 == 0) banner();
    }

    void later(int ticks, Runnable job) {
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

    Component name() { return lang.render(kind.name); }

    private void tell(Msg message, net.kyori.adventure.text.minimessage.tag.resolver.TagResolver... with) {
        for (Player player : watching) lang.send(player, message, with);
    }

    // ---------------------------------------------------------------- sailing

    private static final int PLUNDER_TIME = 2400;

    private void navigate() {
        List<Player> guests = guests();
        if (kind == Kind.WRAITH && age <= 60 && fighting()) {
            ship.sail(ship.x, ship.y + 5.0 / 60, ship.z, ship.yaw);
            ship.world.spawnParticle(Particle.SPLASH, at().add(0, 5 - age / 12., 0), 40, 3, .4, 5, .12);
            return;
        }
        if (quarry != null && fighting() && phase != Phase.AWAY && phase != Phase.DEFEND) {
            fastest = Math.max(fastest * .998, quarry.velocity().length());
            if (rest > 0) rest--;
            if (guests.isEmpty() && age % 20 == station) think();
            if (kind == Kind.LUGGER && (phase == Phase.CHASE || phase == Phase.BROADSIDE) && guests.isEmpty()) {
                double far = flat(quarry.middle()).length();
                // She has no broadside, so she keeps just out of reach and drops fire from there.
                double off = far < kind.range ? 180 + side * 22 : far > kind.range + 14 ? 0 : side * 100;
                sailing.steer(toward(quarry.middle()) + off, off == 0 || far < kind.range ? kind.speed : kind.speed * .55);
                if (far < 55 && --reload <= 0 && fleet.clearShot(this, at().toVector(), quarry.middle())) {
                    reload = kind.reload;
                    gunnery.mark(quarry, leader.mob, false, rules);
                }
                if (far > 130 && since > 100) escaped();
                deserted();
                return;
            }
        }
        switch (phase) {
            case CHASE -> {
                if (quarry == null) { enter(Phase.AWAY); return; }
                Vector ahead = quarry.middle().add(quarry.velocity().multiply(24));
                double far = flat(quarry.middle()).length();
                if (kind == Kind.CUTTER) ahead.add(quarry.bow().multiply(quarry.length + 5));
                sailing.steer(toward(ahead), guests.isEmpty() ? kind.speed : 0);
                if (far < kind.range + 10) {
                    enter(Phase.BROADSIDE);
                    ship.world.playSound(at(), Sound.ITEM_GOAT_HORN_SOUND_2, SoundCategory.HOSTILE, 8, .7f);
                }
                if (far > 130 && since > 100 && guests.isEmpty()) escaped();
                deserted();
            }
            case BROADSIDE -> {
                if (quarry == null) { enter(Phase.AWAY); return; }
                double far = flat(quarry.middle()).length();
                if (kind == Kind.XEBEC && guests.isEmpty() && charge(far)) return;
                double inward = Math.clamp((far - kind.range) * 4, -55, 70);
                double pace = Math.min(kind.speed, .23 + quarry.velocity().length() * .8);
                Vector center = quarry.middle();
                if (kind == Kind.XEBEC) center.add(quarry.bow().multiply(side * quarry.length));
                sailing.steer(toward(center) + side * (90 - inward), guests.isEmpty() ? pace : 0);
                calm = quarry.velocity().lengthSquared() < .004 ? calm + 1 : 0;
                if (--reload <= 0 && far < kind.range + 20) broadside();
                if (far > 90) enter(Phase.CHASE);
                deserted();
            }
            case CLOSE, BOARD -> alongside(guests);
            case MEND -> mend(guests);
            case DEFEND -> {
                ship.still();
                abandoned = guests.isEmpty() ? abandoned + 1 : 0;
                if (abandoned > 200) enter(Phase.AWAY);
            }
            case PLUNDER -> {
                ship.still();
                if (since % 12 == 0) ship.world.spawnParticle(Particle.HAPPY_VILLAGER, ship.at(ship.plan.coffer).add(0, 1, 0), 5, .35, .2, .35, 0);
                idle = near(40).isEmpty() ? idle + 1 : 0;
                if (since > PLUNDER_TIME || idle > 300) founder();
            }
            case SINK -> sink();
            case AWAY -> {
                if (!guests.isEmpty()) { enter(Phase.DEFEND); return; }
                if (quarry != null && !cornered && since > 300 && flat(quarry.middle()).length() < 45 && quarry.crew().stream().anyMatch(Raid::mortal)) {
                    // She cannot shake them off, so she turns and makes an end of it.
                    cornered = true;
                    enter(Phase.CHASE);
                    tell(Msg.PIRATES_CORNERED, Placeholder.component("ship", name()));
                    return;
                }
                Player last = nearest(at().toVector(), 200);
                double course = last == null ? ship.yaw : toward(last.getLocation().toVector()) + 180;
                sailing.steer(course, kind.speed);
                if (since > 700 || near(96).isEmpty()) finish();
            }
            default -> { }
        }
    }

    private Tactics.Sight sight() {
        long left = hands.stream().filter(h -> h.alive() && h.role != Role.MACAW).count();
        strong = (int) Math.max(strong, left);
        int boarders = (int) hands.stream().filter(h -> h.alive() && h.role.boards && !h.leader).count();
        boolean waiting = phase == Phase.BROADSIDE || kind == Kind.LUGGER;
        return new Tactics.Sight(ship.health / ship.maxHealth, left / (double) Math.max(1, strong), boarders,
                quarry.health() / Math.max(1, quarry.maxHealth()), (int) quarry.crew().stream().filter(Raid::mortal).count(),
                cornered || fastest > kind.speed * 1.02, volleys * 3. / Math.max(1, rules.boardAfter), waiting ? Math.min(1, since / 1200.) : 0,
                calm > 160, (int) fleet.ships.stream().filter(r -> r != this && r.fighting() && r.phase != Phase.AWAY).count(),
                station > 0 && fleet.broken(), mended || cornered, spirit);
    }

    /** Once a second the captain looks at both ships and both crews. */
    private void think() {
        var plan = Tactics.decide(kind, sight());
        recall = plan == Tactics.Plan.RUN;
        switch (plan) {
            case RUN -> {
                // Nobody is left behind on the other deck.
                if (hands.stream().anyMatch(h -> h.state == State.LEAP || h.state == State.FIGHT)) return;
                unlash();
                enter(Phase.AWAY);
                tell(Msg.PIRATES_FLEES, Placeholder.component("ship", name()));
            }
            case BOARD -> {
                if (phase != Phase.CHASE && phase != Phase.BROADSIDE || rest > 0 || !fleet.mayBoard(this)
                        || flat(quarry.middle()).length() > kind.range + 20) return;
                enter(Phase.CLOSE);
                abeam = 0;
            }
            case MEND -> {
                if (phase != Phase.BROADSIDE) return;
                mended = true;
                enter(Phase.MEND);
                tell(Msg.PIRATES_MENDS, Placeholder.component("ship", name()));
            }
            case DUEL -> { }
        }
    }

    /** Fifteen seconds out of range to nail planks over the holes. Whoever stays close spoils it. */
    private void mend(List<Player> guests) {
        if (quarry == null) { enter(Phase.AWAY); return; }
        double far = flat(quarry.middle()).length();
        sailing.steer(toward(quarry.middle()) + 180 + side * 25, guests.isEmpty() ? far < kind.range + 40 ? kind.speed : .1 : 0);
        if (far > kind.range + 8 && guests.isEmpty()) {
            ship.health = Math.min(ship.maxHealth, ship.health + ship.maxHealth * .15 / 300);
            if (since % 14 == 0) {
                Vector plank = ship.toWorld(random.nextDouble(-1, 1) * ship.plan.beam, ship.plan.deck + .4, random.nextDouble(-.8, .8) * ship.plan.length);
                ship.world.playSound(plank.toLocation(ship.world), Sound.BLOCK_WOOD_PLACE, SoundCategory.HOSTILE, 3, .8f);
                ship.world.spawnParticle(Particle.BLOCK, plank.toLocation(ship.world), 10, .3, .3, .3, .05, Material.SPRUCE_PLANKS.createBlockData(), true);
            }
        }
        if (since > 300 || since > 140 && far < kind.range) enter(Phase.CHASE);
        deserted();
    }

    /** The hunter commits to the last bearing after the horn. A miss costs a whole pass. */
    private boolean charge(double far) {
        if (ram < 0) { ram++; return false; }
        if (ram == 0) {
            if (since < 45 || far > 36 || !fleet.clearShot(this, at().toVector(), quarry.middle())) return false;
            tell(Msg.PIRATES_RAM);
            ship.world.playSound(at(), Sound.ITEM_GOAT_HORN_SOUND_7, SoundCategory.HOSTILE, 6, .65f);
        }
        ram++;
        double aim = toward(quarry.middle().add(quarry.velocity().multiply(14)));
        if (ram <= 50) {
            ship.world.spawnParticle(Particle.FLAME, ship.toWorld(0, ship.plan.deck + 1, ship.plan.length).toLocation(ship.world), 9, .45, .4, .45, .04);
            sailing.steer(aim, .16);
        } else {
            sailing.steer(ship.yaw, kind.speed * 1.45);
            Vector bow = ship.toWorld(0, 0, ship.plan.length);
            Vector local = quarry.toLocal(bow);
            if (Math.abs(local.getX() - quarry.midX) < quarry.beam + 2 && Math.abs(local.getZ() - quarry.midZ) < quarry.length + 2) {
                gunnery.burst(quarry, bow, leader.mob, rules);
                ram = -260;
            }
        }
        if (ram > 102) ram = -260;
        return true;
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
            sailing.steer(toward(wide.add(quarry.velocity().multiply(20))), guests.isEmpty() ? Math.min(kind.speed, quarry.velocity().length() + .08 + far * .012) : 0);
        } else {
            // Keep pace with the other hull and close what is left of the gap.
            double reach = Math.min(far, phase == Phase.BOARD ? .34 : .05 + far * .016);
            Vector step = far < .02 ? new Vector() : way.clone().multiply(reach / far);
            Vector drift = quarry.velocity().setY(0);
            if (drift.length() > kind.speed) drift.multiply(kind.speed / drift.length());
            step.add(drift);
            float yaw = Platform.wrap(ship.yaw + Math.clamp(Platform.wrap(heading - ship.yaw), -1.8, 1.8));
            ship.speed = 0;
            double nx = ship.x + step.getX(), nz = ship.z + step.getZ();
            if ((far > .04 || drift.lengthSquared() > 1e-5 || Math.abs(Platform.wrap(heading - ship.yaw)) > .2) && sailing.free(nx, nz, yaw)) ship.sail(nx, ship.y, nz, yaw);
            else ship.still();
        }
        if (phase == Phase.CLOSE) {
            if (far < 4.5 && Math.abs(Platform.wrap(heading - ship.yaw)) < 25) grapple();
            else if (since > 700) {
                volleys = 0;
                rest = 200;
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
            rest = 200;
            enter(Phase.CHASE);
            return;
        }
        if (since % 16 == 0) {
            hands.stream().filter(h -> h.state == State.POST && h.role.boards && !h.leader).findFirst().ifPresent(h -> {
                Player prey = crew.prey(h);
                if (prey != null) crew.leap(h, quarry, prey.getLocation().toVector());
            });
        }
        boolean cleared = hands.stream().noneMatch(h -> h.role.boards && !h.leader);
        idle = cleared && guests.isEmpty() ? idle + 1 : 0;
        if (idle == 120) tell(Msg.PIRATES_TAUNT);
        // Nobody came. The leader crosses instead.
        if (idle > 560) hands.stream().filter(h -> h.leader && h.state == State.POST).findFirst().ifPresent(h -> {
            Player prey = crew.prey(h);
            if (prey != null) crew.leap(h, quarry, prey.getLocation().toVector());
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

    void lost() {
        quarry = null;
        unlash();
        abandoned = 0;
        ship.speed = 0;
        enter(Phase.DEFEND);
    }

    // ---------------------------------------------------------------- guns

    private void broadside() {
        List<Hand> gunners = hands.stream().filter(h -> h.gunner && h.state == State.POST).toList();
        Vector there = ship.toLocal(quarry.middle());
        if (kind == Kind.KETCH && !gunners.isEmpty()) {
            reload = kind.reload;
            if (fleet.clearShot(this, at().toVector(), quarry.middle())) gunnery.mark(quarry, gunners.getFirst().mob, true, rules);
            return;
        }
        if (gunners.isEmpty() || Math.abs(there.getZ()) > 11 || Math.abs(there.getX()) < 6) {
            reload = 10;
            return;
        }
        reload = kind.reload + random.nextInt(30);
        volleys++;
        int shot = 0;
        double low = ship.plan.guns.stream().mapToDouble(Blueprint.Point::y).min().orElse(0);
        for (Blueprint.Point gun : ship.plan.guns) {
            if (gun.x() * there.getX() < 0) continue;
            Hand gunner = gunners.get(shot % gunners.size());
            int wait = shot++ * 9 + (kind == Kind.GALLEON && gun.y() > low + .5 ? 26 : 0);
            later(wait, () -> fuse(gun, gunner));
        }
    }

    /** One second of burning match, then the shot. */
    private void fuse(Blueprint.Point gun, Hand gunner) {
        if (phase != Phase.BROADSIDE && phase != Phase.CLOSE) return;
        Location breech = ship.at(new Blueprint.Point(gun.x() * .38, gun.y() + .5, gun.z()));
        ship.world.playSound(breech, Sound.ENTITY_TNT_PRIMED, SoundCategory.HOSTILE, 3, 1.1f);
        if (gunner.alive() && gunner.role == Role.GUNNER) stage.play(gunner.mob, "shoot");
        for (int i = 0; i < 20; i += 2) later(i, () -> {
            Location now = ship.at(new Blueprint.Point(gun.x() * .38, gun.y() + .5, gun.z()));
            ship.world.spawnParticle(Particle.SMALL_FLAME, now, 2, .05, .05, .05, .01, null, true);
            ship.world.spawnParticle(Particle.SMOKE, now, 4, .06, .1, .06, .02, null, true);
        });
        later(20, () -> {
            if (quarry == null || !gunner.alive() || phase != Phase.BROADSIDE && phase != Phase.CLOSE) return;
            Vector muzzle = ship.toWorld(gun.x(), gun.y(), gun.z());
            if (gunner.state != State.POST || !fleet.clearShot(this, muzzle, quarry.middle())) return;
            boolean spare = quarry.health() < quarry.maxHealth() * rules.spare;
            double harm = Math.max(rules.shipLeast, quarry.maxHealth() * rules.shipShare);
            // Shots at a beaten ship go wide: they want the cargo above water.
            Vector aim = quarry.middle().add(new Vector(0, spare ? -2.5 : 1.1, 0));
            if (kind == Kind.XEBEC) aim.add(quarry.bow().multiply(side * quarry.length * .7));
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

    // ---------------------------------------------------------------- endings

    boolean fighting() { return phase != Phase.PLUNDER && phase != Phase.SINK && !over(); }

    void checkLeader() {
        if (leader != null && !leader.alive() && fighting()) victory();
    }

    void victory() {
        if (!fighting()) return;
        enter(Phase.PLUNDER);
        ship.speed = 0;
        idle = 0;
        disarm();
        loot.roll(ship, kind.id(), lang, true);
        if (over()) return;
        ship.unlock();
        tell(Msg.PIRATES_BEATEN, Placeholder.component("ship", name()));
        tell(Msg.PIRATES_CLAIM);
        ship.world.playSound(ship.at(ship.plan.coffer), Sound.BLOCK_CHEST_OPEN, SoundCategory.BLOCKS, 3, .8f);
        ship.world.playSound(at(), Sound.UI_TOAST_CHALLENGE_COMPLETE, SoundCategory.HOSTILE, 4, 1);
    }

    /** No live fuse, summoned hand or delayed attack survives surrender. */
    private void disarm() {
        queue.clear();
        due.clear();
        unlash();
        gunnery.stop();
        chains.forEach(Grapple::remove);
        chains.clear();
        for (Hand h : hands) {
            if (h.alive()) ship.world.spawnParticle(Particle.CLOUD, h.mob.getLocation(), 8, .3, .5, .3, .03);
            h.mob.remove();
        }
        hands.clear();
    }

    /** Damage from a player's guns. */
    void hull(double amount, Location at) {
        if (claiming || phase == Phase.SINK || phase == Phase.OVER || amount <= 0) return;
        checkLeader();
        ship.health -= amount;
        ship.world.playSound(at, Sound.ENTITY_ZOMBIE_ATTACK_WOODEN_DOOR, SoundCategory.HOSTILE, 1.4f, .7f);
        ship.world.spawnParticle(Particle.BLOCK, at, (int) Math.min(40, 8 + amount * 3), .4, .4, .4, .1, Material.DARK_OAK_PLANKS.createBlockData(), true);
        if (ship.health <= 0) founder();
    }

    private void founder() {
        boolean fought = phase != Phase.PLUNDER;
        enter(Phase.SINK);
        disarm();
        if (fought) {
            loot.roll(ship, kind.id(), lang, false);
            tell(Msg.PIRATES_SUNK, Placeholder.component("ship", name()));
            ship.world.playSound(at(), Sound.ENTITY_GENERIC_EXPLODE, SoundCategory.HOSTILE, 6, .6f);
            ship.world.spawnParticle(Particle.EXPLOSION, at().add(0, 1.5, 0), 14, 2.4, 1, 5, 0, null, true);
        } else loot.spill(ship);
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
        if (since > 330) finish();
    }

    /** Open the hoard, or explain why it stays shut. */
    void open(Player player) {
        if (phase != Phase.PLUNDER) {
            if (phase != Phase.SINK) lang.send(player, Msg.PIRATES_LOCKED);
            return;
        }
        loot.open(player);
    }

    /** True for anyone who ever served on this ship, the dead included. */
    boolean crewed(Entity entity) { return roll.contains(entity.getUniqueId()); }
    boolean holds(Entity entity) { return hands.stream().anyMatch(h -> h.mob.equals(entity)); }

    void finish() {
        if (phase == Phase.OVER) return;
        phase = Phase.OVER;
        try {
            loot.spill(ship);
        } finally {
            watching.forEach(p -> p.hideBossBar(bar));
            watching.clear();
            disarm();
            ship.destroy();
        }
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
    private double toward(Vector point) { return Math.toDegrees(Math.atan2(-(point.getX() - ship.x), point.getZ() - ship.z)); }

    /** Players standing on the pirates' own deck. */
    private List<Player> guests() {
        var found = new ArrayList<Player>();
        for (Player player : watching) {
            Vector feet = player.getLocation().toVector(), local = ship.toLocal(feet);
            if (player.getWorld() == ship.world && mortal(player) && Math.abs(local.getX()) < ship.plan.beam + .5 && Math.abs(local.getZ()) < ship.plan.length + 1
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
            if (!player.isOnline() || player.getWorld() != ship.world || player.getGameMode() == GameMode.SPECTATOR || player.isDead()) continue;
            double far = player.getLocation().toVector().distanceSquared(at) * (mortal(player) ? 1 : 4);
            if (far < closest) {
                closest = far;
                best = player;
            }
        }
        return best;
    }
}
