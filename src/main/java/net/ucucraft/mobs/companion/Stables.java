package net.ucucraft.mobs.companion;

import com.destroystokyo.paper.entity.ai.VanillaGoal;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextDecoration;
import net.kyori.adventure.text.minimessage.tag.resolver.Placeholder;
import net.kyori.adventure.text.minimessage.tag.resolver.TagResolver;
import net.ucucraft.mobs.companion.Mount.Mode;
import net.ucucraft.mobs.lang.LangManager;
import net.ucucraft.mobs.lang.Msg;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.event.inventory.*;
import org.bukkit.event.player.*;
import org.bukkit.event.world.EntitiesLoadEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.*;
import java.util.random.RandomGenerator;

/** Wild herds, taming, tack, cargo and everything else about mounts that is not the ride itself. */
public final class Stables implements Listener {
    public static final List<String> ORDERS = List.of("tame", "feed", "saddle", "chest", "info", "clear");
    private static final int TACK = 0, CHEST = 1, MODE = 3, FACTS = 4, FREE = 8;

    private final JavaPlugin plugin;
    private final Wardrobe wardrobe;
    private final LangManager lang;
    private final RandomGenerator random;
    private final Mount.Keys keys;
    private final Riding riding;
    private final Ledger ledger;
    private final Map<UUID, Mount> mounts = new HashMap<>();
    /** Owners whose animal is on its way out of a sleeping chunk. */
    private final Set<UUID> calling = new HashSet<>();
    private int tick;

    public Stables(JavaPlugin plugin, Wardrobe wardrobe, LangManager lang, RandomGenerator random) {
        this.plugin = plugin;
        this.wardrobe = wardrobe;
        this.lang = lang;
        this.random = random;
        keys = Mount.Keys.of(plugin);
        riding = new Riding(plugin, wardrobe);
        ledger = new Ledger(plugin);
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this::tick, 1, 1);
        Bukkit.getScheduler().runTaskTimer(plugin, this::lookout, 300, 400);
        // Chunks that were already loaded, for example the spawn area.
        Bukkit.getScheduler().runTask(plugin, () -> {
            for (World world : Bukkit.getWorlds()) for (var animal : world.getLivingEntities()) adopt(animal);
        });
    }

    private boolean enabled() { return plugin.getConfig().getBoolean("mounts.enabled", true); }

    /** Whether a player rides something that swims. */
    public static boolean afloat(Player player) {
        return player.getVehicle() != null && player.getVehicle().getScoreboardTags().contains(Riding.RAFT);
    }

    // ---------------------------------------------------------------- birth and return

    /** A wild one. Mounts are plain animals of ours, so nothing else manages or restores them. */
    public LivingEntity hatch(Steed steed, Location at, boolean adult) {
        return hatch(steed, at, adult, steed == null ? null : coat(steed, at), 1);
    }

    private LivingEntity hatch(Steed steed, Location at, boolean adult, String coat, double size) {
        if (steed == null) return null;
        Class<? extends Animals> body = steed.swims() ? Turtle.class : Horse.class;
        var animal = at.getWorld().spawn(at, body, CreatureSpawnEvent.SpawnReason.CUSTOM, a -> {
            var data = a.getPersistentDataContainer();
            data.set(keys.steed(), PersistentDataType.STRING, steed.slug());
            data.set(keys.coat(), PersistentDataType.STRING, coat);
            data.set(keys.size(), PersistentDataType.DOUBLE, size);
            // An untamed one leaves with its chunk, so herds never pile up in the save.
            a.setPersistent(false);
            if (adult) a.setAdult(); else a.setBaby();
        });
        adopt(animal);
        animal.setHealth(Objects.requireNonNull(animal.getAttribute(Attribute.MAX_HEALTH)).getValue());
        var m = mounts.get(animal.getUniqueId());
        if (m != null) wardrobe.act(animal, "spawn");
        return animal;
    }

    private String coat(Steed steed, Location at) {
        var coats = wardrobe.coats(steed);
        if (steed == Steed.GREAT_SALAMANDER) {
            String biome = at.getBlock().getBiome().getKey().getKey();
            if (biome.contains("frozen") || biome.contains("ice") || biome.contains("snow") || "glacier".equals(wardrobe.land(at))) return coats.get(2);
            return biome.contains("basalt") || biome.contains("sulfur") || at.getY() < 0 ? coats.get(1) : coats.getFirst();
        }
        return random.nextInt(4) > 0 || coats.size() < 2 ? coats.getFirst() : coats.get(1 + random.nextInt(coats.size() - 1));
    }

    /** Take charge of an animal that carries our mark, fresh or from a saved chunk. */
    private void adopt(LivingEntity animal) {
        var steed = Steed.of(animal.getPersistentDataContainer().getOrDefault(keys.steed(), PersistentDataType.STRING, ""));
        if (steed == null || mounts.containsKey(animal.getUniqueId())) return;
        var m = new Mount(animal, steed, keys);
        mounts.put(animal.getUniqueId(), m);
        set(animal, Attribute.MAX_HEALTH, steed.health * (m.steed.swims() ? Math.sqrt(m.size) : 1));
        set(animal, Attribute.SCALE, steed.hidden * m.size);
        set(animal, Attribute.MOVEMENT_SPEED, steed.wild);
        set(animal, Attribute.STEP_HEIGHT, steed.step);
        set(animal, Attribute.JUMP_STRENGTH, steed.jump);
        set(animal, Attribute.KNOCKBACK_RESISTANCE, steed.giant() || steed.swims() ? 1 : .4);
        if (steed == Steed.CRAGLEAP_RAM) set(animal, Attribute.FALL_DAMAGE_MULTIPLIER, 0);
        else set(animal, Attribute.SAFE_FALL_DISTANCE, steed == Steed.GREAT_SALAMANDER ? 12 : 8);
        animal.setSilent(true);
        animal.setCanPickupItems(false);
        animal.setRemoveWhenFarAway(false);
        if (animal instanceof Horse horse) {
            goals(horse, m.tame());
            horse.setTamed(m.tame());
            if (m.tame()) horse.setOwner(Bukkit.getOfflinePlayer(m.owner));
        } else if (animal instanceof Mob mob) {
            mob.setAware(false);
            mob.setGravity(false);
        }
        dress(m);
        if (m.tame()) ledger.note(m, false);
    }

    private static void goals(Horse horse, boolean tame) {
        var goals = Bukkit.getMobGoals();
        goals.removeGoal(horse, VanillaGoal.HORSE_RUN_AROUND_LIKE_CRAZY);
        goals.removeGoal(horse, VanillaGoal.HORSE_RANDOM_STAND);
        goals.removeGoal(horse, VanillaGoal.BREED);
        goals.removeGoal(horse, VanillaGoal.TEMPT);
        if (!tame) return;
        // A tame one waits or follows. It never wanders off.
        goals.removeGoal(horse, VanillaGoal.WATER_AVOIDING_RANDOM_STROLL);
        goals.removeGoal(horse, VanillaGoal.RANDOM_STROLL);
        goals.removeGoal(horse, VanillaGoal.HORSE_MOUNT_PANIC);
        goals.removeGoal(horse, VanillaGoal.PANIC);
        goals.removeGoal(horse, VanillaGoal.FOLLOW_PARENT);
    }

    private static void set(LivingEntity animal, Attribute key, double value) {
        var found = animal.getAttribute(key);
        if (found == null) {
            animal.registerAttribute(key);
            found = animal.getAttribute(key);
        }
        if (found != null) found.setBaseValue(value);
    }

    /** Model, tack and the hidden saddle that lets a client steer. */
    private void dress(Mount m) {
        if (!wardrobe.harness(m.animal, m.steed, m.coat, m.size * (m.adult ? 1 : .5)))
            plugin.getLogger().warning("No model for mount " + m.coat);
        wardrobe.layer(m.animal, "saddle", m.saddle != null);
        if (m.steed.chests > 0) wardrobe.layer(m.animal, "chest", m.chests > 0);
        if (!(m.animal instanceof Horse horse)) return;
        ItemStack worn = null;
        if (m.saddle != null) {
            worn = new ItemStack(Material.SADDLE);
            worn.editMeta(meta -> {
                // The same saddle, but without a picture of its own: the model draws the tack.
                var slot = meta.getEquippable();
                slot.setSlot(EquipmentSlot.SADDLE);
                slot.setModel(null);
                slot.setCanBeSheared(false);
                meta.setEquippable(slot);
            });
        }
        horse.getInventory().setSaddle(worn);
        // Feet in leather do not sink into powder snow. Nothing is drawn for it.
        if (m.steed == Steed.WOOLLY_MAMMOTH) horse.getEquipment().setBoots(new ItemStack(Material.LEATHER_BOOTS));
    }

    @EventHandler public void load(EntitiesLoadEvent event) {
        for (Entity entity : event.getEntities()) if (entity instanceof LivingEntity animal) adopt(animal);
    }

    @EventHandler public void leave(EntityRemoveEvent event) {
        var m = mounts.remove(event.getEntity().getUniqueId());
        if (m == null) return;
        for (var seat : m.seats) if (seat != null) seat.remove();
        if (m.menu != null) for (var viewer : List.copyOf(m.menu.getViewers())) viewer.closeInventory();
        if (!m.tame()) return;
        if (event.getCause() == EntityRemoveEvent.Cause.UNLOAD || event.getCause() == EntityRemoveEvent.Cause.PLAYER_QUIT) ledger.note(m, false);
        else if (event.getCause() != EntityRemoveEvent.Cause.TRANSFORMATION) ledger.strike(m.animal.getUniqueId());
    }

    // ---------------------------------------------------------------- daily life

    private void tick() {
        tick++;
        for (Mount m : List.copyOf(mounts.values())) {
            if (!m.valid()) continue;
            try {
                riding.tick(m, tick);
                wardrobe.pose(m.animal, !m.steed.swims() && m.animal.isInWater() && !m.animal.isOnGround(), m.climbing);
                if ((tick + m.animal.getEntityId()) % 10 == 0) look(m);
            } catch (RuntimeException broken) {
                plugin.getLogger().log(java.util.logging.Level.WARNING, "A mount failed: " + m.steed.slug(), broken);
                riding.release(m);
            }
        }
        if (tick % 600 == 0) ledger.save();
    }

    /** Twice a second. */
    private void look(Mount m) {
        var animal = m.animal;
        if (!m.adult && animal instanceof Ageable age && age.isAdult()) {
            m.adult = true;
            dress(m);
        }
        if (random.nextInt(60) == 0) voice(m, m.steed.voice);
        if (m.menu != null) for (var viewer : List.copyOf(m.menu.getViewers()))
            if (viewer.getWorld() != animal.getWorld() || viewer.getLocation().distanceSquared(animal.getLocation()) > 144) viewer.closeInventory();
        var driver = m.driver();
        if (!m.tame()) {
            if (driver != null && tick % 30 < 10) buck(m, driver);
            return;
        }
        if (tick % 200 < 10) ledger.note(m, driver != null);
        boolean waits = driver == null && m.mode == Mode.STAY && !m.steed.swims() && !animal.isInWater();
        if (waits && m.speed < .01) wardrobe.layer(animal, "sit", true);
        else if (!waits) wardrobe.layer(animal, "sit", false);
        if (driver != null || m.mode == Mode.STAY || !(animal instanceof Horse horse) || horse.isLeashed()) return;
        var owner = Bukkit.getPlayer(m.owner);
        if (owner == null || owner.isDead() || owner.getGameMode() == GameMode.SPECTATOR || owner.getWorld() != animal.getWorld()) return;
        double far = owner.getLocation().distanceSquared(animal.getLocation()), near = 5 + animal.getWidth();
        if (far > 32 * 32) {
            if (owner.isOnGround() && !owner.isFlying()) bring(m, owner);
        } else if (far > near * near) horse.getPathfinder().moveTo(owner, far > 144 ? 1.5 : 1.1);
        else horse.getPathfinder().stopPathfinding();
    }

    private void voice(Mount m, String sound) {
        m.animal.getWorld().playSound(m.animal.getLocation(), sound, SoundCategory.NEUTRAL, m.steed.giant() ? 1.2f : .8f, m.steed.pitch * (m.adult ? 1 : 1.5f) * random.nextFloat(.92f, 1.08f));
    }

    // ---------------------------------------------------------------- trust

    private double trust(LivingEntity animal) { return animal.getPersistentDataContainer().getOrDefault(keys.trust(), PersistentDataType.DOUBLE, 0.); }

    private static boolean hungry(ItemStack item, Steed steed) { return steed.food.contains(item.getType().name()); }

    /** A player offers something to a wild animal. Sea creatures arrive here before they are ours. */
    public void court(Player player, LivingEntity animal) {
        var steed = Steed.of(Objects.requireNonNullElse(wardrobe.slug(animal), ""));
        if (steed != null && steed.swims() && enabled()) court(player, animal, steed, player.getInventory().getItemInMainHand());
    }

    private void court(Player player, LivingEntity animal, Steed steed, ItemStack held) {
        if (!player.hasPermission("mobs.mount.tame")) {
            lang.send(player, Msg.NO_PERMISSION);
            return;
        }
        if (!hungry(held, steed)) {
            say(player, Msg.MOUNT_WARY, Placeholder.component("food", favourites(steed)));
            return;
        }
        if (animal instanceof Ageable age && !age.isAdult()) {
            say(player, Msg.MOUNT_YOUNG);
            return;
        }
        var ours = mounts.get(animal.getUniqueId());
        if (steed.swims() && ours == null && wardrobe.size(animal) < .8) {
            say(player, Msg.MOUNT_SMALL);
            return;
        }
        if (full(player)) return;
        eat(player, animal, held);
        double trust = Math.min(1, trust(animal) + random.nextDouble(.13, .22));
        animal.getPersistentDataContainer().set(keys.trust(), PersistentDataType.DOUBLE, trust);
        if (steed.swims() && trust >= 1) {
            if (ours != null) tame(ours, player); else befriend(player, animal, steed);
            return;
        }
        say(player, !steed.swims() && trust >= .5 ? Msg.MOUNT_READY : Msg.MOUNT_TRUST, Placeholder.unparsed("trust", String.valueOf(Math.round(trust * 100))));
    }

    private void eat(Player player, LivingEntity animal, ItemStack held) {
        if (player.getGameMode() != GameMode.CREATIVE) held.subtract();
        player.swingMainHand();
        var mouth = animal.getLocation().add(Riding.ahead(animal.getBodyYaw()).multiply(animal.getWidth() * .6)).add(0, animal.getHeight() * .7, 0);
        animal.getWorld().spawnParticle(Particle.HEART, mouth, 2, .4, .3, .4, 0);
        animal.getWorld().playSound(mouth, Sound.ENTITY_GENERIC_EAT, SoundCategory.NEUTRAL, 1, .8f);
        wardrobe.act(animal, "eat");
    }

    /** The wild one under a rider decides every second and a half. */
    private void buck(Mount m, Player driver) {
        double trust = trust(m.animal);
        if (random.nextDouble() < trust * .6) {
            tame(m, driver);
            return;
        }
        if (random.nextInt(3) == 0) return;
        m.data().set(keys.trust(), PersistentDataType.DOUBLE, Math.min(1, trust + .08));
        wardrobe.act(m.animal, "jump");
        voice(m, m.steed.pain);
        m.animal.removePassenger(driver);
        var away = Riding.ahead(m.animal.getYaw() + (random.nextBoolean() ? 90 : -90)).multiply(.45).setY(.35);
        Bukkit.getScheduler().runTaskLater(plugin, () -> driver.setVelocity(away), 2);
        say(driver, Msg.MOUNT_THROWN);
    }

    private boolean full(Player player) {
        int cap = plugin.getConfig().getInt("mounts.per-player", 5);
        if (ledger.of(player.getUniqueId()).size() < cap) return false;
        say(player, Msg.MOUNT_FULL, Placeholder.unparsed("count", String.valueOf(cap)));
        return true;
    }

    private void tame(Mount m, Player player) {
        m.owner = player.getUniqueId();
        m.mode = Mode.STAY;
        m.data().remove(keys.trust());
        m.animal.setPersistent(true);
        m.write();
        if (m.animal instanceof Horse horse) {
            horse.setTamed(true);
            horse.setOwner(player);
            goals(horse, true);
        }
        ledger.note(m, true);
        ledger.save();
        var at = m.animal.getLocation().add(0, m.animal.getHeight(), 0);
        at.getWorld().spawnParticle(Particle.HEART, at, 12, m.animal.getWidth() * .5, .5, m.animal.getWidth() * .5, 0);
        at.getWorld().playSound(at, Sound.ENTITY_PLAYER_LEVELUP, SoundCategory.NEUTRAL, .7f, 1.3f);
        say(player, m.steed.swims() ? Msg.MOUNT_TAMED_SEA : Msg.MOUNT_TAMED);
        lang.send(player, Msg.MOUNT_HELP, Placeholder.component("name", name(m)));
    }

    /** A sea creature leaves the wild shoal and becomes an animal that is saved with the world. */
    private void befriend(Player player, LivingEntity wild, Steed steed) {
        var at = wild.getLocation();
        var own = hatch(steed, at, true, wardrobe.coat(wild), wardrobe.size(wild));
        wild.remove();
        var m = mounts.get(own.getUniqueId());
        if (m != null) tame(m, player);
    }

    // ---------------------------------------------------------------- hands on

    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void touch(PlayerInteractEntityEvent event) {
        if (!(event.getRightClicked() instanceof LivingEntity animal)) return;
        var m = mounts.get(animal.getUniqueId());
        if (m == null) return;
        var player = event.getPlayer();
        var held = player.getInventory().getItemInMainHand();
        boolean owner = m.owns(player);
        // Names and leads work as on any animal, but only for the owner.
        if (owner && (held.getType() == Material.NAME_TAG || held.getType() == Material.LEAD || m.animal instanceof Mob mob && mob.isLeashed() && held.isEmpty() && player.isSneaking())) return;
        event.setCancelled(true);
        if (event.getHand() != EquipmentSlot.HAND || player.getGameMode() == GameMode.SPECTATOR) return;
        if (!m.tame()) {
            if (!enabled()) return;
            if (held.isEmpty() && m.adult && trust(animal) >= .5 && m.driver() == null && !full(player) && player.hasPermission("mobs.mount.tame")) riding.board(m, 0, player);
            else court(player, animal, m.steed, held);
            return;
        }
        if (!owner) {
            int seat = Riding.free(m, false);
            var driver = m.driver();
            if (driver == null || !m.owns(driver) || seat < 0) say(player, Msg.MOUNT_NOT_YOURS);
            else if (player.hasPermission("mobs.mount.ride")) riding.board(m, seat, player);
            return;
        }
        if (hungry(held, m.steed) && animal.getHealth() < max(animal)) {
            eat(player, animal, held);
            animal.heal(Math.max(4, max(animal) * .12));
        } else if (held.getType() == Material.SADDLE && m.saddle == null) saddle(m, player, held);
        else if (held.getType() == Material.CHEST && m.chests < m.steed.chests) chest(m, player, held);
        else if (player.isSneaking()) open(m, player);
        else ride(m, player);
    }

    private static double max(LivingEntity animal) { return Objects.requireNonNull(animal.getAttribute(Attribute.MAX_HEALTH)).getValue(); }

    private void saddle(Mount m, Player player, ItemStack held) {
        close(m);
        m.saddle = held.asOne();
        if (player.getGameMode() != GameMode.CREATIVE) held.subtract();
        m.write();
        dress(m);
        m.animal.getWorld().playSound(m.animal.getLocation(), Sound.ENTITY_HORSE_SADDLE, SoundCategory.NEUTRAL, 1, .9f);
        wardrobe.act(m.animal, "hurt");
    }

    private void chest(Mount m, Player player, ItemStack held) {
        if (m.saddle == null) {
            say(player, Msg.MOUNT_NEEDS_SADDLE);
            return;
        }
        close(m);
        m.chests++;
        if (player.getGameMode() != GameMode.CREATIVE) held.subtract();
        m.write();
        dress(m);
        m.animal.getWorld().playSound(m.animal.getLocation(), Sound.ENTITY_DONKEY_CHEST, SoundCategory.NEUTRAL, 1, .9f);
    }

    private void ride(Mount m, Player player) {
        if (!enabled() || !player.hasPermission("mobs.mount.ride")) {
            lang.send(player, Msg.NO_PERMISSION);
            return;
        }
        if (!m.adult) {
            say(player, Msg.MOUNT_YOUNG);
            return;
        }
        int seat = Riding.free(m, true);
        if (seat < 0 || !riding.board(m, seat, player)) return;
        wardrobe.layer(m.animal, "sit", false);
        if (m.animal instanceof Horse horse) horse.getPathfinder().stopPathfinding();
        ledger.note(m, true);
        say(player, m.saddle == null ? Msg.MOUNT_NEEDS_SADDLE : switch (m.steed) {
            case ISLEBACK_TURTLE -> Msg.MOUNT_RIDE_RAFT;
            case SAILWING_MANTA -> Msg.MOUNT_RIDE_MANTA;
            case VERDANT_ELEPHANT, WOOLLY_MAMMOTH, BRISTLEBACK_WARBOAR -> Msg.MOUNT_RIDE_POWER;
            case GREAT_SALAMANDER -> Msg.MOUNT_RIDE_CLIMB;
            default -> Msg.MOUNT_RIDE_JUMP;
        });
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void leap(HorseJumpEvent event) {
        var m = mounts.get(event.getEntity().getUniqueId());
        if (m == null) return;
        if (m.steed.jump > 0) {
            wardrobe.act(m.animal, "jump");
            return;
        }
        // No room to jump in these, so the key does something better.
        if (m.driver() != null) riding.special(m, m.driver());
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void swing(PlayerAnimationEvent event) {
        var player = event.getPlayer();
        if (event.getAnimationType() != PlayerAnimationType.ARM_SWING || player.getVehicle() == null || !player.getInventory().getItemInMainHand().isEmpty()) return;
        var m = mounts.get(player.getVehicle().getUniqueId());
        if (m != null && m.driver() == player) riding.special(m, player);
    }

    @EventHandler(ignoreCancelled = true)
    public void off(EntityDismountEvent event) {
        if (!(event.getEntity() instanceof Player player)) return;
        var vehicle = event.getDismounted();
        var m = mounts.get(vehicle.getUniqueId());
        if (m == null) m = mounts.values().stream().filter(x -> Arrays.asList(x.seats).contains(vehicle)).findFirst().orElse(null);
        if (m == null) return;
        // A salamander at home in water does not lose its rider there.
        if (event.isCancellable() && riding.watery(m) && m.animal.isInWater() && !player.isSneaking() && !player.isDead() && player.isOnline() && m.valid()) {
            event.setCancelled(true);
            return;
        }
        var on = m;
        if (player.isDead() || !player.isOnline()) return;
        Bukkit.getScheduler().runTask(plugin, () -> {
            if (!player.isOnline() || player.isDead() || player.getVehicle() != null || player.getWorld() != on.animal.getWorld()
                    || player.getLocation().distanceSquared(on.animal.getLocation()) > 100) return;
            var spot = Riding.beside(on, player);
            if (spot != null) player.teleport(spot);
            player.setFallDistance(0);
        });
    }

    /** The game saves a vehicle inside the leaving player's own file. Step off first, so the animal stays in its chunk. */
    @EventHandler(priority = EventPriority.LOWEST)
    public void quit(PlayerQuitEvent event) {
        var vehicle = event.getPlayer().getVehicle();
        if (vehicle != null && (mounts.containsKey(vehicle.getUniqueId()) || vehicle.getScoreboardTags().contains(Riding.SEAT))) vehicle.eject();
    }

    // ---------------------------------------------------------------- saddlebags

    private static ItemStack button(Material kind, Component title, Component... lines) {
        var item = new ItemStack(kind);
        item.editMeta(meta -> {
            meta.displayName(title.decoration(TextDecoration.ITALIC, false));
            meta.lore(Arrays.stream(lines).map(l -> l.decoration(TextDecoration.ITALIC, false)).toList());
        });
        return item;
    }

    private Component name(Mount m) { return m.animal.customName() != null ? m.animal.customName() : Component.text(title(m.steed)); }

    static String title(Steed steed) {
        var words = new StringJoiner(" ");
        for (String word : steed.slug().split("_")) words.add(Character.toUpperCase(word.charAt(0)) + word.substring(1));
        return words.toString();
    }

    private Component favourites(Steed steed) {
        return Component.join(net.kyori.adventure.text.JoinConfiguration.commas(true), steed.food.stream().map(f -> Component.translatable(Material.valueOf(f).translationKey())).toList());
    }

    private void open(Mount m, Player player) {
        if (m.menu == null) {
            int size = Mount.BUTTONS + Steed.room(m.chests);
            var cargo = m.cargo();
            m.menu = Bukkit.createInventory(m, size, name(m));
            for (int i = 0; i < Math.min(cargo.size(), size - Mount.BUTTONS); i++) m.menu.setItem(Mount.BUTTONS + i, cargo.get(i));
        }
        buttons(m);
        player.openInventory(m.menu);
    }

    private void buttons(Mount m) {
        var none = button(Material.GRAY_STAINED_GLASS_PANE, Component.empty());
        for (int i = 0; i < Mount.BUTTONS; i++) m.menu.setItem(i, none);
        m.menu.setItem(TACK, m.saddle != null ? button(Material.SADDLE, lang.render(Msg.MOUNT_MENU_UNSADDLE))
                : button(Material.LEATHER, lang.render(Msg.MOUNT_MENU_NO_SADDLE)));
        if (m.steed.chests > 0) m.menu.setItem(CHEST, button(Material.CHEST, lang.render(Msg.MOUNT_MENU_CHESTS,
                Placeholder.unparsed("count", String.valueOf(m.chests)), Placeholder.unparsed("most", String.valueOf(m.steed.chests)))));
        if (!m.steed.swims()) m.menu.setItem(MODE, m.mode == Mode.FOLLOW ? button(Material.LIME_DYE, lang.render(Msg.MOUNT_MENU_FOLLOWS))
                : button(Material.CAMPFIRE, lang.render(Msg.MOUNT_MENU_STAYS)));
        m.menu.setItem(FACTS, button(Material.BOOK, name(m).color(NamedTextColor.GOLD),
                lang.render(Msg.MOUNT_MENU_HEALTH, Placeholder.unparsed("health", String.valueOf((int) Math.ceil(m.animal.getHealth()))), Placeholder.unparsed("most", String.valueOf((int) max(m.animal)))),
                lang.render(Msg.MOUNT_MENU_FOOD, Placeholder.component("food", favourites(m.steed)))));
        m.menu.setItem(FREE, button(Material.OAK_DOOR, lang.render(Msg.MOUNT_MENU_FREE)));
    }

    @EventHandler(ignoreCancelled = true)
    public void click(InventoryClickEvent event) {
        if (!(event.getView().getTopInventory().getHolder(false) instanceof Mount m)) return;
        if (!m.valid() || !(event.getWhoClicked() instanceof Player player)) {
            event.setCancelled(true);
            return;
        }
        int slot = event.getRawSlot();
        if (slot >= 0 && slot < Mount.BUTTONS) {
            event.setCancelled(true);
            if (m.owns(player)) press(m, player, slot, event.isShiftClick());
            return;
        }
        // Only full stacks of real items reach the save, after the click has settled.
        Bukkit.getScheduler().runTask(plugin, () -> keep(m));
    }

    @EventHandler(ignoreCancelled = true)
    public void drag(InventoryDragEvent event) {
        if (!(event.getView().getTopInventory().getHolder(false) instanceof Mount m)) return;
        if (!m.valid() || event.getRawSlots().stream().anyMatch(slot -> slot < Mount.BUTTONS)) event.setCancelled(true);
        else Bukkit.getScheduler().runTask(plugin, () -> keep(m));
    }

    @EventHandler public void close(InventoryCloseEvent event) {
        if (event.getInventory().getHolder(false) instanceof Mount m) keep(m);
    }

    private static void keep(Mount m) {
        if (m.menu != null && !m.animal.isDead()) m.stow(m.cargo());
    }

    /** Put the bags away before their size changes. */
    private static void close(Mount m) {
        if (m.menu == null) return;
        keep(m);
        for (var viewer : List.copyOf(m.menu.getViewers())) viewer.closeInventory();
        m.menu = null;
    }

    private void press(Mount m, Player player, int slot, boolean shift) {
        boolean empty = m.cargo().stream().allMatch(Mount::nothing);
        switch (slot) {
            case TACK -> {
                if (m.saddle == null) return;
                if (m.chests > 0) {
                    say(player, Msg.MOUNT_CHESTS_FIRST);
                    return;
                }
                var saddle = m.saddle;
                m.saddle = null;
                after(m, player, saddle);
            }
            case CHEST -> {
                if (m.chests == 0) return;
                if (!empty) {
                    say(player, Msg.MOUNT_EMPTY_FIRST);
                    return;
                }
                var chests = new ItemStack(Material.CHEST, m.chests);
                m.chests = 0;
                after(m, player, chests);
            }
            case MODE -> {
                if (m.steed.swims()) return;
                m.mode = m.mode == Mode.FOLLOW ? Mode.STAY : Mode.FOLLOW;
                if (m.animal instanceof Horse horse) horse.getPathfinder().stopPathfinding();
                m.write();
                buttons(m);
            }
            case FREE -> {
                if (!shift) return;
                release(m);
                say(player, Msg.MOUNT_FREED);
            }
            default -> {}
        }
    }

    private void after(Mount m, Player player, ItemStack given) {
        close(m);
        m.write();
        dress(m);
        give(player, List.of(given));
        m.animal.getWorld().playSound(m.animal.getLocation(), Sound.ITEM_SADDLE_UNEQUIP, SoundCategory.NEUTRAL, 1, 1);
    }

    private static void give(Player player, List<ItemStack> items) {
        for (var left : player.getInventory().addItem(items.toArray(ItemStack[]::new)).values()) player.getWorld().dropItem(player.getLocation(), left);
    }

    /** Back to the wild, with everything it carried on the ground. */
    private void release(Mount m) {
        for (Player rider : m.riders()) rider.leaveVehicle();
        for (var item : m.empty()) m.animal.getWorld().dropItemNaturally(m.animal.getLocation().add(0, .5, 0), item);
        ledger.strike(m.animal.getUniqueId());
        m.owner = null;
        m.write();
        m.animal.remove();
        m.animal.getWorld().spawnParticle(Particle.CLOUD, m.animal.getLocation().add(0, 1, 0), 30, 1, .6, 1, .02);
    }

    /** E while riding opens the saddlebags instead of the horse screen. */
    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void screen(InventoryOpenEvent event) {
        if (!(event.getInventory().getHolder(false) instanceof AbstractHorse horse)) return;
        var m = mounts.get(horse.getUniqueId());
        if (m == null) return;
        event.setCancelled(true);
        if (event.getPlayer() instanceof Player player && m.owns(player)) Bukkit.getScheduler().runTask(plugin, () -> {
            if (m.valid() && player.isOnline()) open(m, player);
        });
    }

    // ---------------------------------------------------------------- harm

    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void harm(EntityDamageEvent event) {
        if (!(event.getEntity() instanceof LivingEntity animal)) return;
        var m = mounts.get(animal.getUniqueId());
        if (m == null) return;
        boolean spared = switch (event.getCause()) {
            case SUFFOCATION, DROWNING, DRYOUT, CRAMMING -> true;
            case LAVA, FIRE, FIRE_TICK, HOT_FLOOR -> riding.molten(m);
            case FREEZE -> m.steed == Steed.WOOLLY_MAMMOTH || m.coat.endsWith("__frost");
            case FALL -> m.steed.swims() || m.steed == Steed.CRAGLEAP_RAM;
            default -> false;
        };
        if (spared) {
            event.setCancelled(true);
            return;
        }
        if (event.getDamageSource().getCausingEntity() instanceof Player player && m.tame()) {
            // Somebody's animal is safe from other players, except in a fight where its rider may fight back.
            boolean duel = m.driver() != null && !m.riders().contains(player) && animal.getWorld().getPVP();
            if (!duel) event.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void hurt(EntityDamageByEntityEvent event) {
        var m = mounts.get(event.getEntity().getUniqueId());
        if (m == null || event.getFinalDamage() <= 0) return;
        wardrobe.act(m.animal, "hurt");
        voice(m, m.steed.pain);
        if (m.driver() != null || !(event.getDamageSource().getCausingEntity() instanceof LivingEntity attacker)) return;
        if (attacker instanceof Player player && (player.getGameMode() == GameMode.CREATIVE || player.getGameMode() == GameMode.SPECTATOR)) return;
        riding.defend(m, attacker);
        // The rest of the family joins in.
        if (!m.tame()) for (Mount kin : mounts.values())
            if (kin != m && kin.steed == m.steed && !kin.tame() && kin.animal.getWorld() == m.animal.getWorld()) riding.defend(kin, attacker);
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void death(EntityDeathEvent event) {
        var m = mounts.get(event.getEntity().getUniqueId());
        if (m == null) return;
        riding.release(m);
        wardrobe.fall(m.animal);
        voice(m, m.steed.pain);
        // The hidden horse would leave its own saddle and leather.
        event.getDrops().clear();
        event.getDrops().addAll(m.empty());
        if (m.steed.giant() || m.steed == Steed.BRISTLEBACK_WARBOAR) event.getDrops().add(new ItemStack(Material.LEATHER, random.nextInt(1, 4)));
        if (!m.tame()) return;
        ledger.strike(m.animal.getUniqueId());
        ledger.save();
        var owner = Bukkit.getPlayer(m.owner);
        if (owner != null) lang.send(owner, Msg.MOUNT_DIED, Placeholder.component("name", name(m)));
    }

    // ---------------------------------------------------------------- the horn

    @EventHandler(priority = EventPriority.HIGH)
    public void horn(PlayerInteractEvent event) {
        if (!event.getAction().isRightClick() || event.useItemInHand() == Event.Result.DENY || event.getItem() == null || event.getItem().getType() != Material.GOAT_HORN) return;
        var player = event.getPlayer();
        if (!enabled() || player.hasCooldown(Material.GOAT_HORN) || player.getVehicle() != null) return;
        var own = ledger.of(player.getUniqueId());
        if (!own.isEmpty()) call(player, own);
    }

    /** The one ridden last comes, if it can stand where the player is. */
    private void call(Player player, List<Ledger.Entry> own) {
        boolean sea = player.isInWater() || water(player) != null;
        var entry = own.stream().filter(e -> Objects.requireNonNull(Steed.of(e.steed())).swims() == sea).findFirst().orElse(own.getFirst());
        boolean swims = Objects.requireNonNull(Steed.of(entry.steed())).swims();
        if (swims && water(player) == null) {
            say(player, Msg.MOUNT_NO_WATER);
            return;
        }
        var awake = mounts.get(entry.animal());
        if (awake != null) {
            arrive(awake, player);
            return;
        }
        var world = Bukkit.getWorld(entry.world());
        if (world == null || !calling.add(player.getUniqueId())) return;
        int x = entry.x() >> 4, z = entry.z() >> 4;
        world.getChunkAtAsync(x, z).thenAccept(chunk -> Bukkit.getScheduler().runTask(plugin, () -> {
            world.addPluginChunkTicket(x, z, plugin);
            chunk.getEntities(); // Asks for the animals of the chunk, which arrive later than its blocks.
            wait(player, entry, world, x, z, 0);
        }));
    }

    private void wait(Player player, Ledger.Entry entry, World world, int x, int z, int tries) {
        var m = mounts.get(entry.animal());
        if (m == null && tries < 20 && player.isOnline()) {
            Bukkit.getScheduler().runTaskLater(plugin, () -> wait(player, entry, world, x, z, tries + 1), 5);
            return;
        }
        calling.remove(player.getUniqueId());
        if (player.isOnline()) {
            if (m != null) arrive(m, player);
            else say(player, Msg.MOUNT_LOST);
        }
        world.removePluginChunkTicket(x, z, plugin);
    }

    private void arrive(Mount m, Player player) {
        if (!m.riders().isEmpty()) {
            say(player, Msg.MOUNT_BUSY);
            return;
        }
        boolean here = m.animal.getWorld() == player.getWorld() && m.animal.getLocation().distanceSquared(player.getLocation()) < 24 * 24;
        if (here && m.animal instanceof Horse horse) {
            if (m.mode == Mode.STAY) {
                m.mode = Mode.FOLLOW;
                m.write();
            }
            wardrobe.layer(m.animal, "sit", false);
            horse.getPathfinder().moveTo(player, 1.5);
            say(player, Msg.MOUNT_COMES);
            return;
        }
        say(player, bring(m, player) ? Msg.MOUNT_COMES : Msg.MOUNT_NO_ROOM);
    }

    private boolean bring(Mount m, Player player) {
        var spot = m.steed.swims() ? water(player) : land(player.getLocation(), 4, 10, m.animal.getWidth(), m.animal.getHeight(), 12);
        if (spot == null) return false;
        close(m);
        if (m.animal instanceof Mob mob && mob.isLeashed()) return false;
        boolean moved = m.animal.teleport(spot);
        if (moved) spot.getWorld().spawnParticle(Particle.CLOUD, spot.clone().add(0, 1, 0), 20, 1, .5, 1, .02);
        return moved;
    }

    private Location water(Player player) {
        var at = player.getLocation();
        double surface = at.getWorld().getSeaLevel() - .12;
        if (Math.abs(at.getY() - surface) > 12) return null;
        for (int tries = 0; tries < 24; tries++) {
            double angle = random.nextDouble(2 * Math.PI), far = 4 + tries * .5;
            var spot = new Location(at.getWorld(), at.getX() + Math.cos(angle) * far, surface - 1.2, at.getZ() + Math.sin(angle) * far, at.getYaw(), 0);
            if (Riding.deep(spot, surface) && Riding.deep(spot.clone().add(2, 0, 0), surface) && Riding.deep(spot.clone().add(-2, 0, 0), surface)
                    && Riding.deep(spot.clone().add(0, 0, 2), surface) && Riding.deep(spot.clone().add(0, 0, -2), surface)) return spot;
        }
        return null;
    }

    /** Firm, level ground with room for the whole body. */
    private Location land(Location at, double least, double most, double wide, double high, int tries) {
        var world = at.getWorld();
        for (int i = 0; i < tries; i++) {
            double angle = random.nextDouble(2 * Math.PI), far = random.nextDouble(least, most);
            int x = (int) Math.floor(at.getX() + Math.cos(angle) * far), z = (int) Math.floor(at.getZ() + Math.sin(angle) * far);
            if (!world.isChunkLoaded(x >> 4, z >> 4)) continue;
            for (int y = at.getBlockY() + 6; y > at.getBlockY() - 8; y--) {
                var spot = new Location(world, x + .5, y, z + .5, random.nextFloat() * 360, 0);
                if (world.getWorldBorder().isInside(spot) && fits(spot, wide, high)) return spot;
            }
        }
        return null;
    }

    private static boolean fits(Location spot, double wide, double high) {
        var world = spot.getWorld();
        int r = (int) Math.ceil(wide / 2 - .5), x = spot.getBlockX(), y = spot.getBlockY(), z = spot.getBlockZ();
        var floor = world.getBlockAt(x, y - 1, z);
        if (floor.isPassable() || floor.isLiquid() || floor.getType() == Material.MAGMA_BLOCK || floor.getType() == Material.CACTUS || Tag.LEAVES.isTagged(floor.getType())) return false;
        for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) for (int dy = dx == 0 && dz == 0 ? 0 : 1; dy < Math.ceil(high); dy++) {
            var block = world.getBlockAt(x + dx, y + dy, z + dz);
            if (!block.isPassable() || block.isLiquid()) return false;
        }
        return true;
    }

    // ---------------------------------------------------------------- herds

    /** Every 20 seconds: now and then a family walks into view of somebody in its home country. */
    private void lookout() {
        var config = plugin.getConfig();
        if (!enabled()) return;
        double chance = config.getDouble("mounts.wild-chance", .05);
        for (Player player : Bukkit.getOnlinePlayers()) {
            var world = player.getWorld();
            if (world.getEnvironment() != World.Environment.NORMAL || !Boolean.TRUE.equals(world.getGameRuleValue(GameRules.SPAWN_MOBS))
                    || player.getGameMode() == GameMode.SPECTATOR || random.nextDouble() >= chance) continue;
            var at = player.getLocation();
            boolean below = wardrobe.below(at);
            String home = wardrobe.land(at);
            var steed = below ? Steed.GREAT_SALAMANDER : !world.isDayTime() ? null
                    : Arrays.stream(Steed.values()).filter(s -> !s.home.isEmpty() && s.home.equals(home)).findFirst().orElse(null);
            if (steed == null || wild(steed, at, 160) > 0) continue;
            int count = below ? 1 : random.nextInt(1, steed.family + 1);
            var first = land(at, 22, 40, steed.giant() ? 3 : 1.4, steed.giant() ? 4 : 2, 10);
            if (first == null || !first.getNearbyPlayers(16).isEmpty() || below != wardrobe.below(first)) continue;
            for (int i = 0; i < count; i++) {
                var spot = i == 0 ? first : land(first, 2, 8, steed.giant() ? 3 : 1.4, steed.giant() ? 4 : 2, 6);
                if (spot != null) hatch(steed, spot, i < 2);
            }
            // Parents bring a young one now and then.
            if (!below && random.nextInt(3) == 0) {
                var spot = land(first, 2, 6, 1.5, 2, 6);
                if (spot != null) hatch(steed, spot, false);
            }
        }
    }

    private long wild(Steed steed, Location at, double range) {
        return mounts.values().stream().filter(m -> !m.tame() && m.steed == steed && m.animal.getWorld() == at.getWorld() && m.animal.getLocation().distanceSquared(at) < range * range).count();
    }

    // ---------------------------------------------------------------- testing

    private void say(Player player, Msg msg, TagResolver... parts) { player.sendActionBar(lang.render(msg, parts)); }

    public List<String> kinds() { return Arrays.stream(Steed.values()).map(Steed::slug).toList(); }

    public void command(CommandSender sender, String[] args) {
        if (!(sender instanceof Player player)) return;
        String order = args.length > 1 ? args[1].toLowerCase(Locale.ROOT) : "";
        var steed = Steed.of(order);
        if (steed != null) {
            var spot = steed.swims() ? water(player) : land(player.getLocation(), 4, 8, steed.giant() ? 3 : 1.4, steed.giant() ? 4 : 2, 30);
            if (spot == null) {
                lang.send(sender, steed.swims() ? Msg.MOUNT_NO_WATER : Msg.MOUNT_NO_ROOM);
                return;
            }
            var coats = wardrobe.coats(steed);
            String coat = args.length > 2 ? coats.stream().filter(c -> c.endsWith("__" + args[2])).findFirst().orElse(coats.getFirst()) : coat(steed, spot);
            hatch(steed, spot, !(args.length > 3 && args[3].equals("baby")), coat, 1);
            return;
        }
        var near = mounts.values().stream().filter(m -> m.valid() && m.animal.getWorld() == player.getWorld())
                .min(Comparator.comparingDouble(m -> m.animal.getLocation().distanceSquared(player.getLocation()))).orElse(null);
        if (order.equals("info")) {
            lang.send(sender, Msg.MOUNT_INFO, Placeholder.unparsed("loaded", String.valueOf(mounts.size())),
                    Placeholder.unparsed("tame", String.valueOf(mounts.values().stream().filter(Mount::tame).count())),
                    Placeholder.unparsed("own", String.valueOf(ledger.of(player.getUniqueId()).size())));
            return;
        }
        if (order.equals("clear")) {
            // Only wild ones. Somebody's animal is not test litter.
            for (Mount m : List.copyOf(mounts.values())) if (!m.tame()) m.animal.remove();
            return;
        }
        if (near == null || !ORDERS.contains(order)) {
            lang.send(sender, Msg.UNKNOWN_COMMAND);
            return;
        }
        switch (order) {
            case "feed" -> give(player, near.steed.food.stream().map(f -> new ItemStack(Material.valueOf(f), 16)).toList());
            case "tame" -> {
                if (!near.tame()) tame(near, player);
            }
            case "saddle" -> {
                if (near.saddle == null) saddle(near, player, new ItemStack(Material.SADDLE));
            }
            case "chest" -> {
                if (near.chests < near.steed.chests) chest(near, player, new ItemStack(Material.CHEST));
            }
            default -> {}
        }
    }

    public void reload() { riding.specials = plugin.getConfig().getBoolean("mounts.specials", true); }

    public void stop() {
        for (Mount m : mounts.values()) {
            for (Player rider : m.riders()) rider.leaveVehicle();
            for (var seat : m.seats) if (seat != null) seat.remove();
            close(m);
            riding.release(m);
            if (m.tame()) ledger.note(m, false);
        }
        ledger.save();
    }
}
