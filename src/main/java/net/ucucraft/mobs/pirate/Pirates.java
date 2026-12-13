package net.ucucraft.mobs.pirate;

import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.ucucraft.mobs.difficulty.DifficultyService;
import net.ucucraft.mobs.lang.LangManager;
import net.ucucraft.mobs.lang.Msg;
import net.ucucraft.mobs.pirate.Hand.Role;
import net.ucucraft.mobs.reward.RewardService;
import org.bukkit.*;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.*;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.PlayerInteractAtEntityEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.random.RandomGenerator;

/** Sends Black Sail ships after players at sea. Needs BlockShips and DefCoreLib; without them it is never created. */
public final class Pirates implements Listener {
    static final String SHOT = "ucm_pirate_shot";
    public static final List<String> KINDS = List.of("sloop", "brig");

    private final JavaPlugin plugin;
    private final Stage stage;
    private final LangManager lang;
    private final RewardService rewards;
    private final DifficultyService difficulty;
    private final RandomGenerator random;
    private final List<Raid> raids = new ArrayList<>();
    private final Map<UUID, Long> rested = new HashMap<>();
    /** Largest hit of each explosion or sweep in the current tick, so one blast counts once per ship. */
    private final Map<UUID, Double> blast = new HashMap<>();
    private int blastTick;

    public Pirates(JavaPlugin plugin, Stage stage, LangManager lang, RewardService rewards, DifficultyService difficulty, RandomGenerator random) {
        this.plugin = plugin;
        this.stage = stage;
        this.lang = lang;
        this.rewards = rewards;
        this.difficulty = difficulty;
        this.random = random;
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this::tick, 1, 1);
        Bukkit.getScheduler().runTaskTimer(plugin, this::lookout, 420, 400);
    }

    public static boolean possible() {
        var plugins = Bukkit.getPluginManager();
        return plugins.isPluginEnabled("BlockShips") && plugins.isPluginEnabled("DefCoreLib");
    }

    private void tick() {
        if (raids.isEmpty()) return;
        for (var all = raids.iterator(); all.hasNext();) {
            Raid raid = all.next();
            try {
                if (!raid.over()) raid.tick();
            } catch (RuntimeException broken) {
                // One bad encounter must not stop the others or stay behind as a ghost ship.
                plugin.getLogger().log(java.util.logging.Level.WARNING, "A pirate raid failed and was removed", broken);
                raid.finish();
            }
            if (raid.over()) all.remove();
        }
    }

    // ---------------------------------------------------------------- when they come

    /** Every 20 seconds, for each crewed ship on the open sea. */
    private void lookout() {
        var config = plugin.getConfig();
        if (!config.getBoolean("pirates.enabled", true) || raids.size() >= config.getInt("pirates.max-raids", 2)) return;
        double chance = config.getDouble("pirates.chance", .04);
        long now = System.currentTimeMillis(), rest = (long) (config.getDouble("pirates.cooldown-minutes", 30) * 60_000);
        rested.values().removeIf(until -> until < now);
        var seen = new HashSet<UUID>();
        for (Player player : Bukkit.getOnlinePlayers()) {
            World world = player.getWorld();
            if (world.getEnvironment() != World.Environment.NORMAL || world.getDifficulty() == Difficulty.PEACEFUL || !Raid.mortal(player)
                    || !Boolean.TRUE.equals(world.getGameRuleValue(GameRules.SPAWN_MOBS)) || rested.containsKey(player.getUniqueId())
                    || !player.getLocation().getBlock().getBiome().getKey().getKey().contains("ocean")) continue;
            Quarry ship = Quarry.under(player);
            if (ship == null || !seen.add(ship.id()) || Math.abs(ship.y - world.getSeaLevel()) > 6 || busy(ship)) continue;
            if (random.nextDouble() >= chance) continue;
            int crew = ship.crew().size();
            boolean brig = random.nextDouble() < config.getDouble("pirates.brig-chance", .2) + .15 * (crew - 1);
            if (send(brig ? "brig" : "sloop", player, ship) == null) {
                for (Player sailor : ship.crew()) rested.put(sailor.getUniqueId(), now + rest);
                return;
            }
        }
    }

    private boolean busy(Quarry ship) {
        return raids.stream().anyMatch(r -> r.quarry != null && r.quarry.id().equals(ship.id())
                || r.ship.world == ship.world && Math.hypot(r.ship.x - ship.x, r.ship.z - ship.z) < 160);
    }

    /** Returns null when the sails are up, otherwise the reason they are not. */
    private Msg send(String kind, Player player, Quarry ship) {
        World world = player.getWorld();
        Blueprint plan;
        try {
            plan = plan(kind);
        } catch (IOException unreadable) {
            plugin.getLogger().warning("ships/" + kind + ".txt: " + unreadable.getMessage());
            return Msg.PIRATES_NO_ROOM;
        }
        Vector middle = ship.middle();
        double course = player.getYaw() + random.nextDouble(-60, 60);
        for (int tries = 0; tries < 14; tries++) {
            Vector way = Platform.heading(course + (tries % 2 == 0 ? 1 : -1) * tries * 13);
            double range = 74 - tries % 4 * 6;
            Vector at = middle.clone().add(way.clone().multiply(range)).setY(world.getSeaLevel() - .1);
            if (!world.getWorldBorder().isInside(at.toLocation(world)) || !open(world, middle, at, ship)) continue;
            float yaw = Platform.wrap(Math.toDegrees(Math.atan2(-(middle.getX() - at.getX()), middle.getZ() - at.getZ())));
            double local = difficulty.localDifficulty(player.getLocation());
            double hull = (kind.equals("brig") ? 170 : 90) * (1 + Math.clamp(local, 0, 100) / 200);
            var vessel = new Vessel(plan, at.toLocation(world), yaw, hull);
            if (!vessel.clear(vessel.x, vessel.z, yaw)) {
                vessel.destroy();
                continue;
            }
            var config = plugin.getConfig();
            var raid = new Raid(kind, vessel, ship, stage, lang, random, new Raid.Rules(
                    config.getDouble("pirates.ship-damage-share", .08), config.getDouble("pirates.ship-damage-least", 2),
                    config.getDouble("pirates.spare-below", .35), config.getDouble("pirates.cannonball-damage", 5),
                    config.getInt("pirates.volleys-before-boarding", 3)), rewards.roll("pirate-" + kind, player, local));
            crew(raid, plan, kind);
            if (raid.hands.stream().noneMatch(h -> h.leader)) {
                raid.finish();
                return Msg.PIRATES_NO_ROOM;
            }
            raids.add(raid);
            for (Player sailor : ship.crew()) {
                lang.send(sailor, Msg.PIRATES_SIGHTED, Placeholder.component("ship", raid.name()));
                sailor.playSound(sailor.getLocation(), Sound.BLOCK_BELL_USE, SoundCategory.HOSTILE, 1.5f, .6f);
                sailor.playSound(sailor.getLocation(), Sound.BLOCK_BELL_RESONATE, SoundCategory.HOSTILE, 1, .6f);
            }
            return null;
        }
        return Msg.PIRATES_NO_ROOM;
    }

    /** Sea all the way from the meeting point to the player, with room to turn. */
    private static boolean open(World world, Vector from, Vector to, Quarry ship) {
        Vector way = to.clone().subtract(from).setY(0);
        double far = way.length();
        way.multiply(1 / far);
        for (double d = ship.length + 4; d <= far + 10; d += 6)
            for (int s = -1; s <= 1; s++)
                if (!Vessel.open(world, from.getX() + way.getX() * d - way.getZ() * s * 9, from.getZ() + way.getZ() * d + way.getX() * s * 9)) return false;
        return true;
    }

    private void crew(Raid raid, Blueprint plan, String kind) {
        boolean brig = kind.equals("brig");
        Vessel ship = raid.ship;
        Blueprint.Point helm = plan.post("helm").getFirst();
        raid.muster(brig ? Role.CAPTAIN : Role.BOATSWAIN, ship.at(helm), helm, true);
        for (Blueprint.Point p : plan.post("gunner")) raid.muster(Role.GUNNER, ship.at(p), p, false);
        for (Blueprint.Point p : plan.post("nest")) raid.muster(Role.MARKSMAN, ship.at(p), p, false);
        for (Blueprint.Point p : plan.post("hermit")) raid.muster(Role.HERMIT, ship.at(p), p, false);
        List<Role> hands = brig ? List.of(Role.DECKHAND, Role.DECKHAND, Role.BOATSWAIN, Role.DECKHAND, Role.MONKEY, Role.RAT, Role.RAT, Role.DECKHAND)
                : List.of(Role.DECKHAND, Role.RAT, Role.DECKHAND, Role.MONKEY, Role.DECKHAND);
        var decks = plan.post("deck");
        for (int i = 0; i < Math.min(hands.size(), decks.size()); i++) raid.muster(hands.get(i), ship.at(decks.get(i)), decks.get(i), false);
        for (int i = 0; i < (brig ? 2 : 1); i++) raid.muster(Role.MACAW, ship.at(helm).add(0, 9 + i, 0), null, false);
    }

    /** An edited copy in the plugin folder wins over the bundled drawing. */
    private Blueprint plan(String kind) throws IOException {
        File own = new File(plugin.getDataFolder(), "ships/" + kind + ".txt");
        InputStream source = own.isFile() ? new FileInputStream(own) : plugin.getResource("ships/" + kind + ".txt");
        if (source == null) throw new FileNotFoundException("no such ship");
        return Blueprint.read(new InputStreamReader(source, StandardCharsets.UTF_8));
    }

    // ---------------------------------------------------------------- operators

    public void command(CommandSender sender, String[] args) {
        String what = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : "";
        if (what.equals("clear")) {
            raids.forEach(Raid::finish);
            sender.sendMessage("Pirate ships removed: " + raids.size());
            raids.clear();
            return;
        }
        if (what.equals("info")) {
            if (raids.isEmpty()) sender.sendMessage("No pirate ships are out.");
            for (Raid r : raids) sender.sendMessage(String.format(Locale.ROOT, "%s %s at %.0f %.0f, hull %.0f/%.0f, crew %s",
                    r.kind, r.phase(), r.ship.x, r.ship.z, r.ship.health, r.ship.maxHealth, r.hands.stream().map(h -> h.role + ":" + h.state).toList()));
            return;
        }
        if (!(sender instanceof Player player) || !KINDS.contains(what)) {
            sender.sendMessage("Use /ucm pirates <sloop|brig|info|clear>. Stand on a BlockShips ship at sea for the first two.");
            return;
        }
        Quarry ship = Quarry.under(player);
        Msg problem = ship == null ? Msg.PIRATES_NEED_SHIP : busy(ship) ? Msg.PIRATES_NO_ROOM : send(what, player, ship);
        if (problem != null) lang.send(player, problem);
    }

    // ---------------------------------------------------------------- the hull under fire

    private Raid of(Entity collider) {
        if (raids.isEmpty() || !(collider instanceof Shulker)) return null;
        for (Raid raid : raids) if (raid.ship.owns(collider)) return raid;
        return null;
    }

    /** LOWEST, so a pirate hull never reaches the plugins that look for player ships. */
    @EventHandler(priority = EventPriority.LOWEST)
    public void onHull(EntityDamageEvent event) {
        Raid raid = of(event.getEntity());
        if (raid == null) {
            // A powder monkey scorches a player's deck about as much as one cannonball, not a third of the ship.
            if (event instanceof EntityDamageByEntityEvent by && by.getDamager() instanceof Creeper && by.getEntity() instanceof Shulker
                    && raids.stream().anyMatch(r -> r.crewed(by.getDamager()))) event.setDamage(Math.min(event.getDamage(), 4));
            return;
        }
        event.setCancelled(true);
        double amount = switch (event.getCause()) {
            case ENTITY_EXPLOSION, BLOCK_EXPLOSION -> event.getDamage() * .6;
            case ENTITY_ATTACK -> Math.min(3, event.getDamage() * .25);
            default -> 0;
        };
        if (amount <= 0) return;
        if (blastTick != Bukkit.getCurrentTick()) {
            blast.clear();
            blastTick = Bukkit.getCurrentTick();
        }
        double before = blast.getOrDefault(raid.ship.id(), 0d);
        if (amount <= before) return;
        blast.put(raid.ship.id(), amount);
        raid.hull(amount - before, event.getEntity().getLocation().add(0, .5, 0));
    }

    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onShot(ProjectileHitEvent event) {
        if (!(event.getHitEntity() instanceof Shulker hull) || Quarry.mechanism(hull) == null) return;
        Projectile shot = event.getEntity();
        if (shot.getScoreboardTags().contains(SHOT)) {
            // A marksman shoots at people. Arrows in a plank do not sink ships.
            event.setCancelled(true);
            shot.remove();
            return;
        }
        Raid raid = of(hull);
        if (raid == null) return;
        boolean hand = shot.getShooter() instanceof Player;
        double amount = switch (shot) {
            case Trident t -> 8;
            case AbstractArrow a -> hand ? 2.5 : 6;
            case SmallFireball f -> 10;
            case Fireball f -> 16;
            case Firework f -> 8;
            case ThrowableProjectile t -> 0;
            default -> 1;
        };
        raid.hull(amount, shot.getLocation());
        if (!(shot instanceof Trident) && !(shot instanceof ThrowableProjectile)) {
            event.setCancelled(true);
            shot.remove();
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onClick(PlayerInteractEntityEvent event) {
        Raid raid = of(event.getRightClicked());
        if (raid == null) return;
        event.setCancelled(true);
        if (event.getHand() == EquipmentSlot.HAND && !(event instanceof PlayerInteractAtEntityEvent) && raid.ship.isCoffer(event.getRightClicked())) raid.open(event.getPlayer());
    }

    /** Planks, waves and each other's shots do not hurt a crew. */
    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void onHurt(EntityDamageEvent event) {
        if (raids.isEmpty() || !(event.getEntity() instanceof Mob mob) || raids.stream().noneMatch(r -> r.holds(mob))) return;
        switch (event.getCause()) {
            case FALL, DROWNING, SUFFOCATION, CRAMMING, HOT_FLOOR, FLY_INTO_WALL -> event.setCancelled(true);
            case PROJECTILE -> {
                if (event instanceof EntityDamageByEntityEvent by && by.getDamager().getScoreboardTags().contains(SHOT)) event.setCancelled(true);
            }
            default -> { }
        }
    }

    public void stop() {
        raids.forEach(Raid::finish);
        raids.clear();
    }
}
