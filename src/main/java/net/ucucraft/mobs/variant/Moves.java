package net.ucucraft.mobs.variant;

import com.destroystokyo.paper.entity.ai.Goal;
import com.destroystokyo.paper.entity.ai.GoalKey;
import com.destroystokyo.paper.entity.ai.GoalType;
import net.ucucraft.mobs.variant.Roster.Variant;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.block.Block;
import org.bukkit.entity.*;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.util.Vector;

import java.util.*;
import java.util.random.RandomGenerator;

/**
 * Attacks beyond the vanilla bite and bow. While a move runs, a goal of the highest priority keeps the mob's own
 * walking and looking goals off, and this class drives the mob every tick. Nothing here is saved with the world
 * and no move breaks blocks.
 */
final class Moves implements Runnable, Listener {
    private static final int RALLIED = 160, CALM = 100;
    private final JavaPlugin plugin;
    private final RandomGenerator random;
    private final Bodies bodies;
    private final Hazards hazards;
    private final GoalKey<Mob> key;
    private final Map<UUID, Fighter> fighters = new LinkedHashMap<>();
    private final Map<UUID, Integer> rallied = new HashMap<>(), pressed = new HashMap<>();
    private boolean enabled = true;
    private int now;

    private static final class Fighter {
        final Mob mob;
        final Variant variant;
        final Kin kin;
        final EnumMap<Move, Integer> ready = new EnumMap<>(Move.class);
        Move move;
        int age, stage, mark, bite, fought, aura, stuck;
        boolean lurking;
        Vector aim, last, drift = new Vector();
        Location post;
        final Set<UUID> struck = new HashSet<>();

        Fighter(Mob mob, Variant variant) {
            this.mob = mob;
            this.variant = variant;
            kin = variant.kin();
        }
        boolean flies() { return kin != null && kin.way == Kin.Way.FLY; }
        boolean rooted() { return kin != null && kin.way == Kin.Way.ROOTED; }
        /** The vanilla walking and looking goals must stay out of the way. */
        boolean held() { return move != null || lurking || flies() || rooted() && mob.getTarget() != null; }
    }

    private final class Hold implements Goal<Mob> {
        private final Fighter f;
        Hold(Fighter f) { this.f = f; }
        @Override public boolean shouldActivate() { return f.held(); }
        @Override public void start() { f.mob.getPathfinder().stopPathfinding(); }
        @Override public GoalKey<Mob> getKey() { return key; }
        @Override public EnumSet<GoalType> getTypes() { return EnumSet.of(GoalType.MOVE, GoalType.LOOK, GoalType.JUMP); }
    }

    Moves(JavaPlugin plugin, RandomGenerator random, Bodies bodies) {
        this.plugin = plugin;
        this.random = random;
        this.bodies = bodies;
        key = GoalKey.of(Mob.class, new NamespacedKey(plugin, "special_move"));
        hazards = new Hazards(this::foes, this::hurt);
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this, 1, 1);
    }

    void enabled(boolean value) { enabled = value; }

    void enlist(LivingEntity entity, Variant v) {
        if (!(entity instanceof Mob mob) || v.moves().isEmpty() && v.kin() == null) return;
        var f = new Fighter(mob, v);
        fighters.put(mob.getUniqueId(), f);
        now = Bukkit.getCurrentTick();
        // Nobody opens with a special move, and neighbours do not move as one.
        for (Move m : v.moves()) f.ready.put(m, now + 30 + random.nextInt(60));
        f.fought = now - CALM;
        Bukkit.getMobGoals().removeGoal(mob, key);
        Bukkit.getMobGoals().addGoal(mob, 0, new Hold(f));
        if (f.flies()) mob.setGravity(false);
    }

    boolean busy(Entity mob) {
        var f = fighters.get(mob.getUniqueId());
        return f != null && f.move != null;
    }

    /** Operator preview: use the move now, whatever the distance. */
    boolean force(LivingEntity mob, Move move) {
        var f = fighters.get(mob.getUniqueId());
        if (f == null || !f.variant.moves().contains(move) || f.mob.getTarget() == null) return false;
        if (f.move != null) end(f);
        begin(f, move, f.mob.getTarget());
        return true;
    }

    void stop() { hazards.clear(); }

    @Override
    public void run() {
        now = Bukkit.getCurrentTick();
        hazards.tick(now);
        rallied.values().removeIf(until -> until < now);
        if (now % 200 == 0) pressed.values().removeIf(at -> at < now - 40);
        for (var all = fighters.values().iterator(); all.hasNext();) {
            Fighter f = all.next();
            if (!f.mob.isValid() || f.mob.isDead()) {
                // A dead flier drops out of the air while its last clip plays.
                if (f.flies()) f.mob.setGravity(true);
                all.remove();
                continue;
            }
            if (!f.mob.hasAI() || bodies.arriving(f.mob) && f.move == null) continue;
            if (f.aura > now) aura(f);
            if (f.move != null) {
                f.age++;
                play(f);
            } else {
                if (f.variant.moves().contains(Move.HIDE)) lurk(f);
                if (f.lurking) continue;
                if (f.flies()) fly(f);
                else if (f.rooted() && f.mob.getTarget() != null) face(f, f.mob.getTarget().getLocation(), 9);
                if (f.kin == Kin.BORER && now % 4 == 0 && f.mob.getVelocity().setY(0).lengthSquared() > .001) dirt(f.mob.getLocation(), 8, .5);
                if (enabled && (now + f.mob.getEntityId()) % 4 == 0) consider(f);
            }
        }
    }

    // ================================================================ choosing
    private void consider(Fighter f) {
        Mob mob = f.mob;
        LivingEntity target = mob.getTarget();
        if (f.variant.moves().isEmpty() || target == null || target.isDead() || target.getWorld() != mob.getWorld() || mob.getVehicle() != null
                || mob instanceof Creeper creeper && creeper.getFuseTicks() > 0 || !f.flies() && mob.isInWater()
                || pressed.getOrDefault(target.getUniqueId(), 0) > now - 12) return;
        double distance = mob.getLocation().distance(target.getLocation());
        boolean sight = mob.hasLineOfSight(target), level = Math.abs(mob.getLocation().getY() - target.getLocation().getY()) < 2.5;
        var open = new ArrayList<Move>();
        for (Move m : f.variant.moves()) {
            if (m == Move.HIDE || f.ready.getOrDefault(m, 0) > now || distance > m.most || distance < (f.rooted() ? 0 : m.least)) continue;
            boolean fits = switch (m) {
                case RALLY -> allies(f).size() > 0;
                case MEND -> allies(f).stream().anyMatch(Moves::wounded) || wounded(mob);
                case BURROW -> level && ground(mob.getLocation()) && ground(target.getLocation());
                case CHARGE, ROLL, SPIKES, QUAKE, SLAM, LUNGE, SPIN -> sight && level;
                case GUARD -> sight && mob.getHealth() < health(mob);
                default -> sight;
            };
            if (fits) open.add(m);
        }
        if (!open.isEmpty()) begin(f, open.get(random.nextInt(open.size())), target);
    }

    private void begin(Fighter f, Move move, LivingEntity target) {
        f.move = move;
        f.age = f.stage = f.mark = f.stuck = 0;
        f.struck.clear();
        f.aim = flat(f.mob, target);
        f.last = f.mob.getLocation().toVector();
        pressed.put(target.getUniqueId(), now);
        f.mob.getPathfinder().stopPathfinding();
        bodies.act(f.mob, move.clip());
        sound(f.mob.getLocation(), move.sound, 1.1f, move.pitch);
    }

    private void end(Fighter f) {
        Move move = f.move;
        f.move = null;
        f.fought = now;
        if (move == null) return;
        f.ready.put(move, now + (f.rooted() ? 34 : move.rest + random.nextInt(move.rest / 2)));
        // Leave a breath between two different moves.
        for (Move m : f.variant.moves()) f.ready.merge(m, now + 24, Math::max);
        bodies.hold(f.mob, move.clip() + "_on", false);
    }

    // ================================================================ playing
    private void play(Fighter f) {
        Mob mob = f.mob;
        Move move = f.move;
        LivingEntity target = mob.getTarget();
        boolean gone = target == null || target.isDead() || target.getWorld() != mob.getWorld();
        int since = f.age - move.lands;
        if (since < 0) {
            if (gone) { if (move != Move.RALLY && move != Move.MEND) { end(f); return; } }
            else if (since < -3 || move == Move.SPIT || move == Move.WEB || move == Move.VOLLEY || move == Move.HURL) {
                // The aim settles just before the blow, which leaves time to step aside.
                f.aim = flat(mob, target);
                face(f, target.getLocation(), 25);
            }
            still(f, since);
            if (move == Move.SPIKES && f.age % 4 == 0) hazards.omen(mob.getLocation(), f.aim, 8);
            if (move == Move.QUAKE && f.age % 3 == 0) ring(mob.getLocation(), 5, Particle.CRIT, 24);
            if (move == Move.CHARGE && f.age % 5 == 0) dirt(mob.getLocation(), 10, .4);
            if (move == Move.BURROW) dirt(mob.getLocation(), 14, .5);
            return;
        }
        if (since == 0) land(f, target, gone);
        else if (f.move != null) follow(f, target, gone, since);
        if (f.move != null && since >= move.lasts) end(f);
    }

    /** Stand, or hover, during the wind-up. */
    private void still(Fighter f, int since) {
        if (f.flies()) f.mob.setVelocity(f.move == Move.DIVE ? f.aim.clone().multiply(-.1).setY(.16) : new Vector(0, .02 * Math.sin(now * .4), 0));
        else if (f.mob.isOnGround()) f.mob.setVelocity(new Vector(0, f.mob.getVelocity().getY(), 0));
        if (f.move == Move.LUNGE && since > -3 && !f.rooted()) f.mob.setVelocity(f.aim.clone().multiply(.34));
    }

    private void land(Fighter f, LivingEntity target, boolean gone) {
        Mob mob = f.mob;
        Location at = mob.getLocation();
        World world = mob.getWorld();
        String trait = f.variant.trait();
        switch (f.move) {
            case SLAM -> {
                Location hit = at.clone().add(f.aim.clone().multiply(1.9));
                world.spawnParticle(Particle.BLOCK, hit, 40, .7, .1, .7, .1, under(hit));
                world.spawnParticle(Particle.DUST_PLUME, hit, 12, .6, .1, .6, .04);
                sound(hit, "item.mace.smash_ground", .9f, .9f);
                for (var v : foes(mob, hit, 2.1)) if (hurt(mob, v, 1.6, f.aim.clone().multiply(.25).setY(.36))) stun(v, 30);
            }
            case LUNGE -> {
                sound(at, "item.trident.throw", 1, f.rooted() ? .6f : 1);
                double reach = f.rooted() ? 4.6 : 4.2;
                for (double d = .8; d <= reach; d += .8) {
                    Location p = at.clone().add(f.aim.clone().multiply(d)).add(0, Math.min(1.1, mob.getHeight() * .6), 0);
                    if (!p.getBlock().isPassable()) break;
                    world.spawnParticle(Particle.CRIT, p, 3, .1, .1, .1, .02);
                    for (var v : foes(mob, p, 1.05)) if (f.struck.add(v.getUniqueId())) hurt(mob, v, f.rooted() ? 1 : 1.5, f.aim.clone().multiply(.5).setY(.2));
                }
                if (f.rooted()) sound(at, "entity.evoker_fangs.attack", .8f, .8f);
            }
            case CHARGE, ROLL, SPIN, GUARD, BREATH -> {
                bodies.hold(mob, f.move.clip() + "_on", true);
                sound(at, switch (f.move) { case CHARGE -> "entity.goat.long_jump"; case ROLL -> "entity.armadillo.brush"; case SPIN -> "entity.breeze.whirl"; case GUARD -> "item.shield.block"; default -> breath(trait); }, 1, .7f);
            }
            case POUNCE -> {
                if (gone) return;
                f.drift = arc(at, target.getLocation(), .08, 11);
                mob.setVelocity(f.drift);
                sound(at, "entity.ravager.step", .8f, 1.4f);
            }
            case DIVE -> {
                if (gone) { end(f); return; }
                bodies.hold(mob, "dive_on", true);
                f.aim = target.getLocation().add(0, target.getHeight() * .5, 0).toVector().subtract(at.toVector()).normalize();
                sound(at, "entity.phantom.swoop", 1, 1.4f);
            }
            case SPIKES -> hazards.spikes(mob, at, f.aim, spike(f.variant), 8, now);
            case QUAKE -> {
                world.spawnParticle(Particle.BLOCK, at, 60, 1, .1, 1, .2, under(at));
                sound(at, "entity.generic.explode", .6f, .6f);
                sound(at, "item.mace.smash_ground_heavy", 1, .7f);
            }
            case HURL, BOMB -> {
                if (gone) return;
                Location from = at.clone().add(0, mob.getHeight() + .3, 0);
                boolean bomb = f.move == Move.BOMB;
                hazards.lob(mob, from, target.getLocation().add(target.getVelocity().setY(0).multiply(6)), bomb ? bomb(f.variant) : boulder(f.variant), bomb ? .62f : f.kin == Kin.GOLEM ? 1.05f : .7f, bomb);
                sound(from, bomb ? "entity.snowball.throw" : "entity.ender_dragon.flap", 1, .7f);
            }
            case SPIT -> { if (!gone) spit(f, target, 0, 1); }
            case WEB -> {
                if (gone) return;
                Throws.launch(mob, muzzle(f), shot(muzzle(f), target, 1.1), new ItemStack(Material.COBWEB)).addScoreboardTag(Throws.WEB);
                sound(at, "block.cobweb.place", 1, .7f);
            }
            case VOLLEY -> { if (!gone) volley(f, target); }
            case HOOK -> {
                if (gone || !mob.hasLineOfSight(target) || at.distance(target.getLocation()) > Move.HOOK.most + 1.5) return;
                f.stage = 1;
                tether(f, target);
                if (target instanceof Player player && player.isBlocking()) {
                    f.stage = 0;
                    sound(target.getLocation(), "item.shield.block", 1, 1);
                    return;
                }
                hurt(mob, target, .5, new Vector());
                var pull = at.toVector().subtract(target.getLocation().toVector());
                double far = pull.length();
                target.setVelocity(pull.setY(0).normalize().multiply(Math.min(1.25, far * .17)).setY(.32));
                sound(target.getLocation(), "entity.fishing_bobber.retrieve", 1.2f, .6f);
            }
            case ROAR -> {
                Location mouth = mob.getEyeLocation();
                sound(at, trait.equals("hush") ? "entity.warden.roar" : "entity.ravager.roar", 1.2f, 1);
                world.spawnParticle(trait.equals("hush") ? Particle.SONIC_BOOM : Particle.GUST, mouth.add(f.aim), 1);
                for (var v : foes(mob, at, 7.5)) {
                    var away = flat(mob, v);
                    v.setVelocity(away.multiply(.95).setY(.3));
                    v.addPotionEffect(new PotionEffect(PotionEffectType.DARKNESS, 70, 0));
                    v.addPotionEffect(new PotionEffect(PotionEffectType.WEAKNESS, 60, 0));
                }
            }
            case BURROW -> {
                bodies.sink(mob);
                f.mark = 0;
            }
            case BLINK -> {
                Location behind = gone ? null : behind(mob, target);
                if (behind == null) { bodies.surface(mob, 1.6f); end(f); return; }
                world.spawnParticle(Particle.PORTAL, at.add(0, 1, 0), 30, .4, .8, .4, .4);
                mob.teleport(behind);
                sound(behind, "entity.enderman.teleport", 1, 1.1f);
                // An enderman unfolds by itself after a jump.
                if (!(mob instanceof Enderman)) bodies.surface(mob, 1.6f);
            }
            case RALLY -> {
                for (Mob ally : allies(f)) cheer(ally);
                cheer(mob);
                f.aura = now + RALLIED + 60;
                sound(at, "item.goat_horn.sound.2", 1.4f, 1);
                ring(at, 5, Particle.TOTEM_OF_UNDYING, 40);
            }
            case MEND -> {
                var all = new ArrayList<>(allies(f));
                all.add(mob);
                for (Mob ally : all) {
                    if (ally.getHealth() >= health(ally)) continue;
                    ally.setHealth(Math.min(health(ally), ally.getHealth() + health(ally) * (ally == mob ? .15 : .35)));
                    world.spawnParticle(Particle.HEART, ally.getLocation().add(0, ally.getHeight() + .3, 0), 4, .3, .2, .3);
                    line(mob.getEyeLocation(), ally.getLocation().add(0, ally.getHeight() / 2, 0), Particle.HAPPY_VILLAGER, null);
                }
                sound(at, "block.beacon.power_select", .8f, 1.5f);
            }
            case HIDE -> {}
        }
    }

    private void follow(Fighter f, LivingEntity target, boolean gone, int since) {
        Mob mob = f.mob;
        Location at = mob.getLocation();
        switch (f.move) {
            case CHARGE -> {
                if (f.stage == 1) { // Dazed against a wall, or slowing down after a hit.
                    if (since % 4 == 0) mob.getWorld().spawnParticle(Particle.CRIT, mob.getEyeLocation().add(0, .5, 0), 5, .4, .1, .4, .1);
                    if (since >= f.mark) end(f);
                    return;
                }
                if (since % 2 == 0) dirt(at, 5, .3);
                if (since % 5 == 0) sound(at, "entity.horse.gallop", .8f, .7f);
                double speed = Math.min(.62, .3 + since * .05);
                for (var v : foes(mob, at.clone().add(f.aim).add(0, .6, 0), 1.2 + mob.getWidth() * .3))
                    if (f.struck.add(v.getUniqueId()) && hurt(mob, v, 1.7, f.aim.clone().multiply(1.25).setY(.45))) { sound(at, "entity.goat.ram_impact", 1.2f, .7f); f.stage = 1; f.mark = since + 10; }
                if (f.stage == 0 && !dash(f, speed)) {
                    f.stage = 1;
                    f.mark = since + 34;
                    bodies.hold(mob, "charge_on", false);
                    bodies.hurt(mob);
                    mob.setVelocity(f.aim.clone().multiply(-.25).setY(.2));
                    sound(at, "entity.goat.ram_impact", 1.2f, .6f);
                }
            }
            case ROLL -> {
                if (since % 3 == 0) dirt(at, 6, .4);
                if (since % 6 == 0) { sound(at, "entity.armadillo.land", .9f, .6f); f.struck.clear(); }
                for (var v : foes(mob, at.clone().add(0, .6, 0), 1.35))
                    if (f.struck.add(v.getUniqueId()) && hurt(mob, v, 1.2, f.aim.clone().multiply(.7).setY(.3))) f.aim.multiply(-1);
                Vector before = f.aim.clone();
                if (!dash(f, .46)) { // Bounce off whichever side is blocked.
                    boolean x = blocked(at, new Vector(before.getX(), 0, 0)), z = blocked(at, new Vector(0, 0, before.getZ()));
                    f.aim = new Vector(x || !z ? -before.getX() : before.getX(), 0, z || !x ? -before.getZ() : before.getZ()).normalize();
                    f.stuck = 0;
                    sound(at, "entity.armadillo.peek", 1, .5f);
                } else if (!gone && since % 10 == 0) f.aim.multiply(2).add(flat(mob, target)).normalize();
            }
            case POUNCE -> {
                // Air slows a mob quickly. Keep the pace of the jump until it lands or hits.
                if (f.struck.isEmpty() && !mob.isOnGround()) mob.setVelocity(f.drift.clone().setY(mob.getVelocity().getY()));
                for (var v : foes(mob, at.clone().add(0, .5, 0), 1.3 + mob.getWidth() * .25))
                    if (f.struck.add(v.getUniqueId())) hurt(mob, v, 1.4, f.aim.clone().multiply(.35).setY(.25));
                if (since > 4 && mob.isOnGround()) end(f);
            }
            case DIVE -> {
                mob.setVelocity(f.aim.clone().multiply(.72));
                turn(f, yaw(f.aim), 40);
                for (var v : foes(mob, at.clone().add(0, mob.getHeight() / 2, 0), 1.35))
                    if (f.struck.add(v.getUniqueId())) { hurt(mob, v, 1.5, f.aim.clone().setY(0).multiply(.5).setY(.25)); f.stage = 1; }
                if (f.stage == 1 || since > 4 && (mob.isOnGround() || !at.clone().add(f.aim.clone().multiply(.9)).getBlock().isPassable())) {
                    mob.setVelocity(new Vector(0, .4, 0));
                    f.drift = new Vector(0, .3, 0);
                    end(f);
                }
            }
            case SPIN -> {
                if (!gone) f.aim = flat(mob, target);
                dash(f, .2);
                if (since % 10 == 0) f.struck.clear();
                if (since % 4 == 0) mob.getWorld().spawnParticle(Particle.SWEEP_ATTACK, at.clone().add(0, 1, 0), 1, .7, .1, .7, 0);
                if (since % 9 == 0) sound(at, "entity.player.attack.sweep", .8f, .8f);
                for (var v : foes(mob, at.clone().add(0, 1, 0), 2.1)) if (f.struck.add(v.getUniqueId())) hurt(mob, v, .9, flat(mob, v).multiply(.5).setY(.2));
            }
            case QUAKE -> {
                double r = since * .6;
                if (r > 5.6) return;
                for (int i = 0; i < 6 + r * 5; i++) {
                    double a = 2 * Math.PI * i / (6 + r * 5);
                    Location p = at.clone().add(r * Math.cos(a), .1, r * Math.sin(a));
                    mob.getWorld().spawnParticle(Particle.BLOCK, p, 2, .1, .1, .1, .1, under(p));
                }
                for (var v : foes(mob, at, r + .5)) {
                    double d = v.getLocation().distance(at);
                    if (d < r - .7 || !standing(v) || !f.struck.add(v.getUniqueId())) continue;
                    if (hurt(mob, v, 1.2, flat(mob, v).multiply(.3).setY(.5))) stun(v, 20);
                }
            }
            case SPIT -> { if (since == 4 && f.kin == Kin.IMP && !gone) spit(f, target, 1, 1); }
            case BREATH -> {
                if (!gone && !f.flies()) { f.aim = flat(mob, target); face(f, target.getLocation(), 5); }
                if (f.flies()) mob.setVelocity(new Vector(0, 0, 0));
                still(f, since);
                Location mouth = muzzle(f);
                Vector out = facing(mob);
                if (f.flies() && !gone) out = target.getLocation().add(0, 1, 0).toVector().subtract(mouth.toVector()).normalize();
                for (int i = 0; i < 6; i++) {
                    var puff = out.clone().add(new Vector(random.nextDouble(-.32, .32), random.nextDouble(-.2, .2), random.nextDouble(-.32, .32)));
                    cloud(mouth, puff, f.variant.trait());
                }
                if (since % 10 == 1) for (var v : foes(mob, at, 5.2)) {
                    var to = v.getLocation().toVector().subtract(at.toVector()).setY(0);
                    if (to.lengthSquared() < 1 || to.normalize().dot(out.clone().setY(0).normalize()) > .8 && mob.hasLineOfSight(v)) hurt(mob, v, .7, to.multiply(.12).setY(.05));
                }
                if (since % 6 == 0) sound(at, breath(f.variant.trait()), .6f, .8f);
            }
            case HOOK -> { if (f.stage == 1 && since < 7 && !gone) tether(f, target); }
            case BURROW -> burrow(f, target, gone, since);
            case BLINK -> {
                if (since == 9 && !gone && at.distance(target.getLocation()) < 3) { bodies.strike(mob); face(f, target.getLocation(), 180); hurt(mob, target, 1.15, flat(mob, target).multiply(.35).setY(.2)); }
            }
            case GUARD -> {
                if (!gone) { f.aim = flat(mob, target); face(f, target.getLocation(), 12); }
                still(f, since);
            }
            default -> {}
        }
    }

    private void burrow(Fighter f, LivingEntity target, boolean gone, int since) {
        Mob mob = f.mob;
        Location at = mob.getLocation();
        if (f.stage == 0) {
            dirt(at, 6, .35);
            if (since % 6 == 0) sound(at, "block.rooted_dirt.step", 1.2f, .5f);
            if (!gone) f.aim = flat(mob, target);
            boolean close = gone || at.distanceSquared(target.getLocation()) < 1.2;
            if (close || since > 44 || !dash(f, .36) && f.stuck > 12) { f.stage = 1; f.mark = since; }
        } else if (f.stage == 1) { // The ground boils before it comes up. That is the moment to leave.
            mob.setVelocity(new Vector(0, mob.getVelocity().getY(), 0));
            dirt(at, 22, .7);
            if ((since - f.mark) % 4 == 0) sound(at, "block.rooted_dirt.break", 1.2f, .5f);
            if (since >= f.mark + 12) { f.stage = 2; f.mark = since; bodies.surface(mob, 2.2f); }
        } else if (since == f.mark + 6) {
            sound(at, "entity.evoker_fangs.attack", 1.2f, .6f);
            mob.getWorld().spawnParticle(Particle.BLOCK, at, 50, .8, .3, .8, .2, under(at));
            for (var v : foes(mob, at, 1.9)) hurt(mob, v, 1.6, new Vector(0, .72, 0));
        } else if (since >= f.mark + 14) end(f);
    }

    /** Below the surface nothing can touch it, nor can it bite. */
    private boolean buried(Entity mob) {
        var f = fighters.get(mob.getUniqueId());
        return f != null && f.move == Move.BURROW && f.age >= Move.BURROW.lands && f.stage < 2;
    }

    // ================================================================ flight
    private void fly(Fighter f) {
        Mob mob = f.mob;
        Location at = mob.getLocation();
        LivingEntity target = mob.getTarget();
        boolean hunting = target != null && !target.isDead() && target.getWorld() == mob.getWorld();
        Vector goal;
        if (hunting) {
            Location mid = target.getLocation().add(0, target.getHeight() * .55, 0);
            if (f.kin.keep == 0 && now >= f.bite) goal = mid.toVector();
            else {
                // Circle overhead, every flier its own way round.
                double a = now * .035 * (mob.getEntityId() % 2 == 0 ? 1 : -1) + mob.getEntityId(), r = f.kin.keep == 0 ? 3.4 : f.kin.keep;
                goal = mid.toVector().add(new Vector(r * Math.cos(a), f.kin.keep == 0 ? 1.6 : 3, r * Math.sin(a)));
            }
            if (f.kin.keep == 0 && now >= f.bite && mob.getBoundingBox().expand(.45).overlaps(target.getBoundingBox()) && mob.hasLineOfSight(target)) {
                f.bite = now + 34 + random.nextInt(16);
                bodies.strike(mob);
                mob.attack(target);
                f.drift = flat(mob, target).multiply(-.3).setY(.22);
            }
        } else {
            if (f.post == null || f.post.getWorld() != at.getWorld() || now % 90 == mob.getEntityId() % 90 || f.post.distanceSquared(at) < 1) f.post = perch(at);
            goal = f.post.toVector();
        }
        var way = goal.subtract(at.toVector());
        double far = way.length(), top = hunting ? .32 : .13;
        if (far > .01) way.multiply(Math.min(1, far / 2) / far);
        // Look a little ahead and climb over, or slide along, whatever is there.
        if (way.lengthSquared() > .04) {
            var block = at.getWorld().rayTraceBlocks(at.clone().add(0, mob.getHeight() / 2, 0), way.clone().normalize(), 1.6, FluidCollisionMode.ALWAYS, true);
            if (block != null && block.getHitBlockFace() != null) {
                var face = block.getHitBlockFace().getDirection();
                way.subtract(face.clone().multiply(way.dot(face))).add(face.multiply(.3));
                if (Math.abs(block.getHitBlockFace().getModY()) == 0) way.setY(Math.max(way.getY(), .7));
            }
        }
        f.drift.multiply(.86).add(way.multiply(top * .22));
        if (f.drift.length() > top) f.drift.normalize().multiply(top);
        mob.setVelocity(f.drift.clone().add(new Vector(0, .012 * Math.sin(now * .2 + mob.getEntityId()), 0)));
        mob.setFallDistance(0);
        if (hunting) face(f, target.getLocation(), 20);
        else if (f.drift.clone().setY(0).lengthSquared() > .0004) turn(f, yaw(f.drift), 8);
    }

    /** Somewhere near, in the open, two to four blocks above the ground. */
    private Location perch(Location at) {
        for (int i = 0; i < 8; i++) {
            Location to = at.clone().add(random.nextDouble(-8, 8), random.nextDouble(-2, 2), random.nextDouble(-8, 8));
            if (!to.isChunkLoaded() || !to.getBlock().isEmpty()) continue;
            var below = to.getWorld().rayTraceBlocks(to, new Vector(0, -1, 0), 12, FluidCollisionMode.ALWAYS, true);
            if (below == null) { to.subtract(0, 4, 0); return to; }
            to.setY(below.getHitPosition().getY() + 2 + random.nextDouble(2));
            var path = to.toVector().subtract(at.toVector());
            if (to.getBlock().isEmpty() && path.lengthSquared() > 1 && at.getWorld().rayTraceBlocks(at, path.clone().normalize(), path.length()) == null) return to;
        }
        return at.clone();
    }

    // ================================================================ lying in wait
    private void lurk(Fighter f) {
        Mob mob = f.mob;
        double sense = f.kin == Kin.MIMIC ? 3.4 : 6;
        if (!f.lurking) {
            if (now - f.fought < CALM || now % 10 != 0 || !mob.isOnGround() || mob.isInWater() || nearest(mob, sense * 2.2) != null) return;
            f.lurking = true;
            mob.setTarget(null);
            if (f.kin == Kin.MIMIC) { // A chest stands square on its block.
                Location spot = mob.getLocation().toCenterLocation();
                spot.setY(mob.getY());
                spot.setYaw(Math.round(mob.getYaw() / 90) * 90);
                mob.teleport(spot);
                mob.setBodyYaw(spot.getYaw());
            } else bodies.blend(mob, mob.getLocation().subtract(0, .3, 0).getBlock().getBlockData().getMapColor());
            bodies.hold(mob, "hide_on", true);
            return;
        }
        mob.setVelocity(new Vector(0, mob.getVelocity().getY(), 0));
        if (now % 3 != 0) return;
        Player prey = nearest(mob, sense);
        if (prey != null && mob.hasLineOfSight(prey)) reveal(f, prey);
    }

    private void reveal(Fighter f, LivingEntity prey) {
        if (!f.lurking) return;
        f.lurking = false;
        f.fought = now;
        bodies.hold(f.mob, "hide_on", false);
        bodies.blend(f.mob, null);
        if (prey != null && !exempt(prey)) f.mob.setTarget(prey);
        // The first move follows at once. Surprise is the whole idea.
        f.ready.replaceAll((move, at) -> now + 4);
        sound(f.mob.getLocation(), f.kin == Kin.MIMIC ? "block.chest.open" : "entity.frog.tongue", 1.2f, .6f);
    }

    private Player nearest(Mob mob, double range) {
        return mob.getLocation().getNearbyPlayers(range, p -> !exempt(p)).stream()
                .min(Comparator.comparingDouble(p -> p.getLocation().distanceSquared(mob.getLocation()))).orElse(null);
    }

    // ================================================================ events
    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void onTarget(EntityTargetEvent event) {
        var f = fighters.get(event.getEntity().getUniqueId());
        if (f != null && f.lurking && event.getTarget() != null) event.setCancelled(true);
    }

    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void onHarm(EntityDamageEvent event) {
        if (buried(event.getEntity()) && event.getCause() != EntityDamageEvent.DamageCause.KILL && event.getCause() != EntityDamageEvent.DamageCause.VOID) {
            event.setCancelled(true);
            return;
        }
        var f = fighters.get(event.getEntity().getUniqueId());
        if (f == null) return;
        if (f.flies() && event.getCause() == EntityDamageEvent.DamageCause.FALL) event.setCancelled(true);
        if (!(event instanceof EntityDamageByEntityEvent blow)) return;
        Entity source = blow.getDamager() instanceof Projectile shot && shot.getShooter() instanceof Entity shooter ? shooter : blow.getDamager();
        if (f.lurking) reveal(f, source instanceof LivingEntity living ? living : null);
        f.fought = now;
        int since = f.move == null ? -1 : f.age - f.move.lands;
        if (since < 0) return;
        boolean shell = f.kin == Kin.TORTOISE;
        if (f.move == Move.ROLL || f.move == Move.GUARD && shell) event.setDamage(event.getDamage() * .25);
        else if (f.move == Move.GUARD) {
            var from = source.getLocation().toVector().subtract(f.mob.getLocation().toVector()).setY(0);
            if (from.lengthSquared() > .01 && from.normalize().dot(facing(f.mob)) < .25) return;
            event.setCancelled(true);
        } else return;
        sound(f.mob.getLocation(), shell ? "entity.armadillo.hurt_reduced" : "item.shield.block", 1, .8f);
        f.mob.getWorld().spawnParticle(Particle.CRIT, f.mob.getLocation().add(0, f.mob.getHeight() * .6, 0), 8, .3, .3, .3, .1);
    }

    /** A rallied monster hits harder, with arrows too. */
    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onBlow(EntityDamageByEntityEvent event) {
        Entity source = event.getDamager() instanceof Projectile shot && shot.getShooter() instanceof Entity shooter ? shooter : event.getDamager();
        if (buried(source) && event.getDamager() == source) event.setCancelled(true);
        else if (rallied.containsKey(source.getUniqueId())) event.setDamage(event.getDamage() * 1.3);
    }

    /** Opening a mimic is a way to meet it. */
    @EventHandler(ignoreCancelled = true)
    public void onOpen(PlayerInteractEntityEvent event) {
        var f = fighters.get(event.getRightClicked().getUniqueId());
        if (f != null && f.lurking && !exempt(event.getPlayer())) reveal(f, event.getPlayer());
    }

    /** Newtfolk do not drown, and a borer is no husk. */
    @EventHandler(ignoreCancelled = true)
    public void onTransform(EntityTransformEvent event) {
        var f = fighters.get(event.getEntity().getUniqueId());
        if (f != null && f.kin != null) event.setCancelled(true);
    }

    // ================================================================ blows
    /** Who this mob may hurt: players in play, and whatever it is fighting. */
    private List<LivingEntity> foes(Mob mob, Location at, double radius) {
        var found = new ArrayList<LivingEntity>();
        for (var v : at.getNearbyLivingEntities(radius + 1)) {
            if (v == mob || v.isDead() || exempt(v) || !(v instanceof Player) && v != mob.getTarget()) continue;
            var box = v.getBoundingBox();
            var p = at.toVector();
            double x = Math.max(0, Math.max(box.getMinX() - p.getX(), p.getX() - box.getMaxX())), y = Math.max(0, Math.max(box.getMinY() - p.getY(), p.getY() - box.getMaxY())),
                    z = Math.max(0, Math.max(box.getMinZ() - p.getZ(), p.getZ() - box.getMaxZ()));
            if (x * x + y * y + z * z <= radius * radius * .7) found.add(v);
        }
        return found;
    }

    private static boolean exempt(Entity e) {
        return e instanceof Player p && p.getGameMode() != GameMode.SURVIVAL && p.getGameMode() != GameMode.ADVENTURE;
    }

    /** A share of the mob's own attack damage, so difficulty scaling applies. A raised shield still stops it. */
    private boolean hurt(Mob mob, LivingEntity victim, double share, Vector push) {
        var power = mob.getAttribute(Attribute.ATTACK_DAMAGE);
        double before = victim.getHealth() + victim.getAbsorptionAmount();
        victim.damage((power == null ? 3 : power.getValue()) * share, mob);
        boolean felt = victim.getHealth() + victim.getAbsorptionAmount() < before || victim.isDead();
        if (felt && push.lengthSquared() > 0) victim.setVelocity(push);
        return felt;
    }

    private static void stun(LivingEntity v, int ticks) { v.addPotionEffect(new PotionEffect(PotionEffectType.SLOWNESS, ticks, 2)); }

    private static boolean standing(LivingEntity v) {
        var below = v.getLocation().subtract(0, .25, 0).getBlock();
        return !below.isPassable() || v.isOnGround();
    }

    private void spit(Fighter f, LivingEntity target, int number, double share) {
        Location from = muzzle(f);
        var ball = Throws.launch(f.mob, from, shot(from, target, 1.15).add(new Vector(random.nextDouble(-.03, .03) * number, 0, random.nextDouble(-.03, .03) * number)), new ItemStack(glob(f.variant)));
        if (share != 1) ball.addScoreboardTag(Throws.SHARE + (int) (share * 100));
        hazards.trail(ball, f.variant.trait());
        sound(from, f.variant.trait().equals("ember") ? "entity.blaze.shoot" : "entity.llama.spit", .9f, .9f);
    }

    private void volley(Fighter f, LivingEntity target) {
        Mob mob = f.mob;
        boolean quills = f.kin == Kin.HARPY;
        Location from = quills ? muzzle(f) : mob.getEyeLocation();
        for (int i = quills ? -2 : -1; i <= (quills ? 2 : 1); i++) {
            Vector v = shot(from, target, quills ? 1.3 : 1.55).rotateAroundY(Math.toRadians(i * (quills ? 9 : 11)));
            if (quills) Throws.launch(mob, from, v, new ItemStack(Material.FEATHER)).addScoreboardTag(Throws.SHARE + 80);
            else {
                var arrow = mob.getWorld().spawnArrow(from, v, (float) v.length(), 0);
                arrow.setShooter(mob);
                arrow.setDamage(1.5);
                arrow.setPickupStatus(AbstractArrow.PickupStatus.DISALLOWED);
                arrow.setPersistent(false);
            }
        }
        sound(from, quills ? "entity.phantom.flap" : "item.crossbow.shoot", 1, quills ? 1.5f : .8f);
    }

    // ================================================================ allies
    private List<Mob> allies(Fighter f) {
        return f.mob.getLocation().getNearbyEntitiesByType(Mob.class, 12, m -> m instanceof Enemy && m != f.mob && !m.isDead()).stream().limit(12).toList();
    }
    private static boolean wounded(Mob mob) { return mob.getHealth() < health(mob) * .7; }
    private static double health(LivingEntity e) {
        var most = e.getAttribute(Attribute.MAX_HEALTH);
        return most == null ? e.getHealth() : most.getValue();
    }

    private void cheer(Mob ally) {
        rallied.put(ally.getUniqueId(), now + RALLIED);
        ally.addPotionEffect(new PotionEffect(PotionEffectType.SPEED, RALLIED, 0, true, false));
        ally.getWorld().spawnParticle(Particle.DUST, ally.getLocation().add(0, ally.getHeight() + .4, 0), 10, .25, .15, .25, 0, new Particle.DustOptions(Color.fromRGB(0xffb02e), 1.2f));
    }

    /** The herald stands in a ring, and everyone it spurred on carries a spark until the spell ends. */
    private void aura(Fighter f) {
        if (now % 10 != 0) return;
        var dust = new Particle.DustOptions(banner(f.variant), 1.3f);
        Location at = f.mob.getLocation();
        for (int i = 0; i < 18; i++) {
            double a = 2 * Math.PI * (i + now * .05) / 18;
            at.getWorld().spawnParticle(Particle.DUST, at.clone().add(2.6 * Math.cos(a), .15, 2.6 * Math.sin(a)), 1, 0, 0, 0, 0, dust);
        }
        for (Mob ally : allies(f)) {
            // Late arrivals are spurred on too while the herald's call still rings.
            if (f.aura - now > 60 && !rallied.containsKey(ally.getUniqueId())) cheer(ally);
            if (rallied.containsKey(ally.getUniqueId())) at.getWorld().spawnParticle(Particle.DUST, ally.getLocation().add(0, ally.getHeight() + .35, 0), 2, .12, .06, .12, 0, dust);
        }
    }

    private static Color banner(Variant v) {
        return Color.fromRGB(switch (v.pool()) {
            case "blood_moon" -> 0xd8303a;
            case "solar_eclipse" -> 0xffb13d;
            case "westwood" -> 0x8fc24a;
            case "stormcrown" -> 0x9fdcff;
            case "tsunami", "shiverfjord" -> 0x4fd0e0;
            default -> 0xf5c55a;
        });
    }

    // ================================================================ matter
    static Material glob(Variant v) {
        return switch (v.trait()) {
            case "ember" -> Material.FIRE_CHARGE;
            case "frost" -> Material.SNOWBALL;
            case "dust" -> Material.SAND;
            case "root" -> v.pool().equals("earthquake") ? Material.COBBLESTONE : Material.MOSS_BLOCK;
            case "hush" -> v.kin() == Kin.IMP ? Material.AMETHYST_SHARD : Material.ECHO_SHARD;
            case "mark" -> Material.GLOWSTONE_DUST;
            case "drain" -> v.kin() == Kin.BORER ? Material.BONE_MEAL : Material.INK_SAC;
            case "slow" -> v.kin() == Kin.NEWT ? Material.PRISMARINE_CRYSTALS : Material.PRISMARINE_SHARD;
            default -> Material.SLIME_BALL;
        };
    }
    private static Material boulder(Variant v) {
        return switch (v.slug()) {
            case "lava_crust", "magma_golem" -> Material.MAGMA_BLOCK;
            case "snowbound_porter", "drifting_snow" -> Material.SNOW_BLOCK;
            case "harvest_warden" -> Material.PUMPKIN;
            case "melon_thief" -> Material.MELON;
            case "cave_golem" -> Material.COBBLED_DEEPSLATE;
            default -> Material.COBBLESTONE;
        };
    }
    private static Material bomb(Variant v) { return v.trait().equals("gust") ? Material.TNT : Material.COAL_BLOCK; }
    private static Material spike(Variant v) {
        return switch (v.slug()) {
            case "ice_keel_diver", "icicle_archer" -> Material.BLUE_ICE;
            case "cactus_sentinel" -> Material.CACTUS;
            case "obsidian_caller" -> Material.OBSIDIAN;
            case "crystal_golem" -> Material.AMETHYST_CLUSTER;
            default -> Material.POINTED_DRIPSTONE;
        };
    }
    private static String breath(String trait) {
        return switch (trait) { case "ember" -> "entity.blaze.shoot"; case "frost" -> "entity.player.hurt_freeze"; case "spore" -> "entity.puffer_fish.blow_up"; default -> "entity.breeze.shoot"; };
    }
    private static void cloud(Location from, Vector out, String trait) {
        Object data = null;
        Particle kind = switch (trait) {
            case "ember" -> Particle.FLAME;
            case "frost" -> Particle.SNOWFLAKE;
            case "spore" -> Particle.SNEEZE;
            case "dust" -> Particle.DUST_PLUME;
            case "slow" -> Particle.WHITE_SMOKE;
            default -> Particle.CLOUD;
        };
        // With a count of zero the offset is a direction.
        from.getWorld().spawnParticle(kind, from, 0, out.getX(), out.getY(), out.getZ(), .32, data);
    }

    // ================================================================ geometry
    private static Vector flat(Entity from, Entity to) {
        var d = to.getLocation().toVector().subtract(from.getLocation().toVector()).setY(0);
        return d.lengthSquared() < 1e-4 ? facing(from) : d.normalize();
    }
    private static Vector facing(Entity e) {
        double a = Math.toRadians(e.getYaw());
        return new Vector(-Math.sin(a), 0, Math.cos(a));
    }
    private static float yaw(Vector v) { return (float) Math.toDegrees(Math.atan2(-v.getX(), v.getZ())); }

    private static void face(Fighter f, Location to, float most) {
        var d = to.toVector().subtract(f.mob.getLocation().toVector());
        if (d.getX() * d.getX() + d.getZ() * d.getZ() > 1e-4) turn(f, yaw(d), most);
    }
    private static void turn(Fighter f, float want, float most) {
        float have = f.mob.getYaw(), off = ((want - have) % 360 + 540) % 360 - 180;
        float yaw = have + Math.clamp(off, -most, most);
        f.mob.setRotation(yaw, 0);
        f.mob.setBodyYaw(yaw);
    }

    /** Where spittle and breath leave the body. */
    private static Location muzzle(Fighter f) {
        double up = f.kin == null ? f.mob.getHeight() * .84 : switch (f.kin) { case NEWT -> 1.25; case BORER -> 2; case SNAPPER -> 1.7; case WASP -> .6; case HARPY -> 1.3; case IMP -> .9; case ANTLION, SALAMANDER -> .5; default -> f.mob.getHeight() * .7; };
        return f.mob.getLocation().add(0, up, 0).add(facing(f.mob).multiply(.7));
    }

    /** Launch velocity for a snowball or arrow at this speed, leading a moving target a little. */
    private static Vector shot(Location from, LivingEntity target, double speed) {
        Location to = target.getLocation().add(0, target.getHeight() * .5, 0);
        double time = Math.max(1, from.distance(to) / speed);
        var v = to.toVector().add(target.getVelocity().setY(0).multiply(Math.min(8, time) * .6)).subtract(from.toVector()).multiply(1 / time);
        return v.setY(v.getY() + .5 * .03 * time * (speed > 1.4 ? 1.7 : 1));
    }
    /** Velocity that covers the way in the given ticks under this gravity. */
    static Vector arc(Location from, Location to, double gravity, int ticks) {
        var v = to.toVector().subtract(from.toVector());
        double far = Math.hypot(v.getX(), v.getZ());
        double y = v.getY() / ticks + gravity * ticks / 2;
        v.setY(0);
        if (far > .01) v.multiply(Math.min(.95, far / ticks) / far);
        return v.setY(Math.clamp(y, .2, .8));
    }

    /**
     * Push the mob along its aim. It steps up single blocks and refuses to run off a cliff or into lava.
     * False when something stopped it.
     */
    private boolean dash(Fighter f, double speed) {
        Mob mob = f.mob;
        var here = mob.getLocation().toVector();
        double gone = Math.hypot(here.getX() - f.last.getX(), here.getZ() - f.last.getZ());
        f.last = here;
        f.stuck = gone < speed * .3 ? f.stuck + 1 : 0;
        if (!footing(mob.getLocation().add(f.aim.clone().multiply(1.1)))) { mob.setVelocity(new Vector(0, mob.getVelocity().getY(), 0)); return false; }
        double up = mob.getVelocity().getY();
        if (mob.isOnGround() && blocked(mob.getLocation(), f.aim) && !blocked(mob.getLocation().add(0, 1, 0), f.aim)) up = .45;
        mob.setVelocity(f.aim.clone().multiply(speed).setY(up));
        turn(f, yaw(f.aim), 40);
        return f.stuck < 4;
    }
    private static boolean blocked(Location at, Vector way) {
        return way.lengthSquared() > 1e-4 && !at.clone().add(way.clone().normalize().multiply(.95)).add(0, .3, 0).getBlock().isPassable();
    }
    private static boolean footing(Location ahead) {
        for (int i = 1; i >= -4; i--) {
            Block b = ahead.clone().add(0, i, 0).getBlock();
            if (b.getType() == Material.LAVA || b.getType() == Material.FIRE) return false;
            if (!b.isPassable()) return true;
        }
        return false;
    }
    private static boolean ground(Location at) { return footing(at.clone().add(0, -1, 0)) && at.clone().subtract(0, .3, 0).getBlock().isSolid(); }

    /** An open spot at the target's back, or beside it. */
    private Location behind(Mob mob, LivingEntity target) {
        Location at = target.getLocation();
        Vector back = facing(target).multiply(-1);
        for (int turn : new int[]{0, 40, -40, 80, -80, 130, -130}) for (double far : new double[]{2, 1.5}) for (int y : new int[]{0, 1, -1}) {
            Location to = at.clone().add(back.clone().rotateAroundY(Math.toRadians(turn)).multiply(far)).add(0, y, 0);
            if (f(to, mob.getHeight())) {
                to.setDirection(at.toVector().subtract(to.toVector()).setY(0));
                to.setPitch(0);
                return to;
            }
        }
        return null;
    }
    private static boolean f(Location feet, double height) {
        if (feet.clone().subtract(0, .3, 0).getBlock().isPassable()) return false;
        for (int i = 0; i < Math.ceil(height); i++) {
            Block b = feet.clone().add(0, i, 0).getBlock();
            if (!b.isPassable() || b.isLiquid()) return false;
        }
        return true;
    }

    // ================================================================ sight and sound
    private static org.bukkit.block.data.BlockData under(Location at) {
        var b = at.clone().subtract(0, .3, 0).getBlock();
        return b.isSolid() ? b.getBlockData() : Material.DIRT.createBlockData();
    }
    private static void dirt(Location at, int count, double wide) { at.getWorld().spawnParticle(Particle.BLOCK, at.clone().add(0, .1, 0), count, wide, .1, wide, .05, under(at)); }
    private static void ring(Location at, double r, Particle kind, int count) {
        for (int i = 0; i < count; i++) {
            double a = 2 * Math.PI * i / count;
            at.getWorld().spawnParticle(kind, at.clone().add(r * Math.cos(a), .2, r * Math.sin(a)), 1, 0, 0, 0, 0);
        }
    }
    private void tether(Fighter f, LivingEntity target) {
        int color = switch (f.variant.slug()) { case "lily_pad_lurker", "marsh_newt", "snapjaw_vine", "bloodthorn" -> 0xd86a7c; case "kelp_entangler" -> 0x4f8a3a; case "salt_mummy" -> 0xe6dcc0; case "crimson_angler" -> 0xc73543; default -> 0x8b8f96; };
        line(muzzle(f), target.getLocation().add(0, target.getHeight() * .5, 0), Particle.DUST, new Particle.DustOptions(Color.fromRGB(color), 1.1f));
    }
    private static <T> void line(Location from, Location to, Particle kind, T data) {
        var way = to.toVector().subtract(from.toVector());
        int n = (int) Math.ceil(way.length() * 3);
        for (int i = 0; i <= n; i++) from.getWorld().spawnParticle(kind, from.clone().add(way.clone().multiply((double) i / n)), 1, 0, 0, 0, 0, data);
    }
    static void sound(Location at, String sound, float volume, float pitch) { at.getWorld().playSound(at, sound, SoundCategory.HOSTILE, volume, pitch); }
}
