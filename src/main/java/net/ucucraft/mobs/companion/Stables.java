package net.ucucraft.mobs.companion;

import com.destroystokyo.paper.event.entity.EntityAddToWorldEvent;
import net.ucucraft.mobs.lang.LangManager;
import net.ucucraft.mobs.lang.Msg;
import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.entity.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataContainer;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.*;
import java.util.random.RandomGenerator;

/**
 * Horses, donkeys and nautiluses in bodies of ours. Everything a player does with them is the game's own: this class
 * only gives them their looks, voices and numbers, keeps breeds apart and lets wild families appear in their home land.
 */
public final class Stables implements Listener {
    public static final List<String> ORDERS = List.of("tame", "saddle", "chest", "clear");

    private static final class Mount {
        final Animals animal;
        final Steed steed;
        final String coat;
        final double size;
        boolean adult, eating, rearing, saddled, packed;

        Mount(Animals animal, Steed steed, String coat, double size) {
            this.animal = animal;
            this.steed = steed;
            this.coat = coat;
            this.size = size;
            adult = animal.isAdult();
            saddled = saddled(animal);
            packed = animal instanceof ChestedHorse pack && pack.isCarryingChest();
        }

        boolean tame() { return animal instanceof Tameable pet && pet.isTamed(); }
    }

    private final JavaPlugin plugin;
    private final Wardrobe wardrobe;
    private final LangManager lang;
    private final RandomGenerator random;
    private final NamespacedKey breed, coat, size;
    private final Map<UUID, Mount> mounts = new HashMap<>();

    public Stables(JavaPlugin plugin, Wardrobe wardrobe, LangManager lang, RandomGenerator random) {
        this.plugin = plugin;
        this.wardrobe = wardrobe;
        this.lang = lang;
        this.random = random;
        breed = new NamespacedKey(plugin, "steed");
        coat = new NamespacedKey(plugin, "steed_coat");
        size = new NamespacedKey(plugin, "steed_size");
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this::look, 4, 4);
        Bukkit.getScheduler().runTaskTimer(plugin, this::lookout, 300, 400);
        // Chunks that were already loaded, for example the spawn area.
        Bukkit.getScheduler().runTask(plugin, () -> {
            for (World world : Bukkit.getWorlds()) for (var animal : world.getEntitiesByClass(Animals.class)) adopt(animal);
        });
    }

    private boolean enabled() { return plugin.getConfig().getBoolean("mounts.enabled", true); }

    /** Whether a player rides something that swims. */
    public static boolean afloat(Player player) { return player.getVehicle() instanceof AbstractNautilus; }

    // ---------------------------------------------------------------- birth and return

    /** A wild one. */
    public LivingEntity hatch(Steed steed, Location at, boolean adult) {
        return steed == null ? null : hatch(steed, at, adult, coat(steed, at), 1);
    }

    private Animals hatch(Steed steed, Location at, boolean adult, String looks, double large) {
        var animal = at.getWorld().spawn(at, steed.body, CreatureSpawnEvent.SpawnReason.CUSTOM, a -> {
            mark(a, steed, looks, large);
            // An untamed one leaves with its chunk, so herds never pile up in the save.
            a.setPersistent(false);
            if (adult) a.setAdult(); else a.setBaby();
        });
        adopt(animal);
        animal.setHealth(max(animal));
        wardrobe.act(animal, "spawn");
        return animal;
    }

    private void mark(Animals animal, Steed steed, String looks, double large) {
        var data = animal.getPersistentDataContainer();
        data.set(breed, PersistentDataType.STRING, steed.slug());
        data.set(coat, PersistentDataType.STRING, looks);
        data.set(size, PersistentDataType.DOUBLE, large);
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
    private void adopt(Animals animal) {
        var data = animal.getPersistentDataContainer();
        var steed = Steed.of(data.getOrDefault(breed, PersistentDataType.STRING, ""));
        if (steed == null || mounts.containsKey(animal.getUniqueId())) return;
        if (!steed.body.isInstance(animal) || data.has(old("owner"))) {
            renew(animal, steed);
            return;
        }
        var m = new Mount(animal, steed, data.getOrDefault(coat, PersistentDataType.STRING, "sea_" + steed.slug()), data.getOrDefault(size, PersistentDataType.DOUBLE, 1.));
        mounts.put(animal.getUniqueId(), m);
        set(animal, Attribute.MAX_HEALTH, steed.health);
        set(animal, Attribute.SCALE, steed.hidden * m.size);
        set(animal, Attribute.MOVEMENT_SPEED, steed.speed);
        set(animal, Attribute.STEP_HEIGHT, steed.step);
        if (steed.jump > 0) set(animal, Attribute.JUMP_STRENGTH, steed.jump);
        // The ram lives on cliffs and lands on its feet.
        if (steed == Steed.CRAGLEAP_RAM) set(animal, Attribute.SAFE_FALL_DISTANCE, 24);
        // It speaks with a voice of its own.
        animal.setSilent(true);
        dress(m);
    }

    private static void set(LivingEntity animal, Attribute key, double value) {
        var found = animal.getAttribute(key);
        if (found == null) {
            animal.registerAttribute(key);
            found = animal.getAttribute(key);
        }
        if (found != null) found.setBaseValue(value);
    }

    private static double max(LivingEntity animal) { return Objects.requireNonNull(animal.getAttribute(Attribute.MAX_HEALTH)).getValue(); }

    private void dress(Mount m) {
        if (!wardrobe.harness(m.animal, m.steed, m.coat, m.size * (m.adult ? 1 : .5)))
            plugin.getLogger().warning("No model for mount " + m.coat);
        tack(m);
    }

    private void tack(Mount m) {
        boolean saddled = saddled(m.animal), packed = m.animal instanceof ChestedHorse pack && pack.isCarryingChest();
        if (saddled && !m.saddled) sound(m, Sound.ENTITY_HORSE_SADDLE);
        if (packed && !m.packed) sound(m, Sound.ENTITY_DONKEY_CHEST);
        wardrobe.layer(m.animal, "saddle", m.saddled = saddled);
        if (m.animal instanceof ChestedHorse) wardrobe.layer(m.animal, "chest", m.packed = packed);
    }

    /** The hidden animal is mute, so the sounds of its tack are made here. */
    private static void sound(Mount m, Sound sound) { m.animal.getWorld().playSound(m.animal.getLocation(), sound, SoundCategory.NEUTRAL, .7f, 1); }

    private static boolean saddled(Animals animal) {
        var worn = switch (animal) {
            case AbstractHorse horse -> horse.getInventory().getSaddle();
            case AbstractNautilus nautilus -> nautilus.getInventory().getSaddle();
            default -> null;
        };
        return worn != null && !worn.isEmpty();
    }

    /** From a chunk, or from the file of a player who left in the saddle. */
    @EventHandler public void load(EntityAddToWorldEvent event) {
        if (!(event.getEntity() instanceof Animals animal) || !animal.getPersistentDataContainer().has(breed)) return;
        Bukkit.getScheduler().runTask(plugin, () -> {
            if (animal.isValid()) adopt(animal);
        });
    }

    @EventHandler public void leave(EntityRemoveEvent event) { mounts.remove(event.getEntity().getUniqueId()); }

    // ---------------------------------------------------------------- animals of the first version

    private NamespacedKey old(String name) { return new NamespacedKey(plugin, "steed_" + name); }

    /** The first version kept owner, saddle and cargo in fields of its own. Hand them to a vanilla animal, once. */
    private void renew(Animals before, Steed steed) {
        if (!before.isValid()) return;
        PersistentDataContainer data = before.getPersistentDataContainer();
        String owner = data.get(old("owner"), PersistentDataType.STRING);
        byte[] saddle = data.get(old("saddle"), PersistentDataType.BYTE_ARRAY), cargo = data.get(old("cargo"), PersistentDataType.BYTE_ARRAY);
        int chests = data.getOrDefault(old("chests"), PersistentDataType.INTEGER, 0);
        Location at = before.getLocation();
        var now = hatch(steed, at, before.isAdult(), data.getOrDefault(coat, PersistentDataType.STRING, "sea_" + steed.slug()), data.getOrDefault(size, PersistentDataType.DOUBLE, 1.));
        before.remove();
        if (owner == null) return;
        now.customName(before.customName());
        own(now, Bukkit.getOfflinePlayer(UUID.fromString(owner)));
        if (saddle != null) saddle(now, ItemStack.deserializeBytes(saddle));
        var loose = new ArrayList<ItemStack>();
        if (cargo != null) for (var item : ItemStack.deserializeItemsFromBytes(cargo)) if (item != null && !item.isEmpty()) loose.add(item);
        if (now instanceof Donkey donkey && chests > 0) {
            donkey.setCarryingChest(true);
            if (--chests > 0) loose.add(new ItemStack(Material.CHEST, chests));
            // The first two slots hold the saddle and armour.
            var bags = donkey.getInventory();
            for (int slot = 2; slot < bags.getSize() && !loose.isEmpty(); slot++) bags.setItem(slot, loose.removeFirst());
        } else if (chests > 0) loose.add(new ItemStack(Material.CHEST, chests));
        for (var item : loose) at.getWorld().dropItem(at, item, i -> i.setUnlimitedLifetime(true));
        tack(Objects.requireNonNull(mounts.get(now.getUniqueId())));
    }

    private static void own(Animals animal, AnimalTamer owner) {
        animal.setPersistent(true);
        if (!(animal instanceof Tameable pet)) return;
        pet.setTamed(true);
        pet.setOwner(owner);
    }

    private static void saddle(Animals animal, ItemStack saddle) {
        if (animal instanceof AbstractHorse horse) horse.getInventory().setSaddle(saddle);
        else if (animal instanceof AbstractNautilus nautilus) nautilus.getInventory().setSaddle(saddle);
    }

    // ---------------------------------------------------------------- daily life

    /** Five times a second: show what the hidden animal is doing. */
    private void look() {
        for (Mount m : List.copyOf(mounts.values())) {
            if (!m.animal.isValid() || m.animal.isDead()) continue;
            if (m.adult != m.animal.isAdult()) {
                m.adult = !m.adult;
                dress(m);
            } else tack(m);
            if (m.steed.giant()) pair(m);
            if (m.animal instanceof AbstractHorse horse) {
                if (horse.isEatingGrass() && !m.eating) wardrobe.act(horse, "eat");
                if (horse.isRearing() && !m.rearing) wardrobe.act(horse, "jump");
                m.eating = horse.isEatingGrass();
                m.rearing = horse.isRearing();
            }
            if (random.nextInt(150) == 0) voice(m, m.steed.voice);
        }
    }

    /** Parents must come within three blocks of each other. The two giants are wider than that, so help them over the last step. */
    private void pair(Mount m) {
        boolean love = m.animal.isLoveMode();
        m.animal.setCollidable(!love);
        if (!love) return;
        for (Mount other : mounts.values()) {
            if (other == m || other.steed != m.steed || !other.animal.isLoveMode() || other.animal.getWorld() != m.animal.getWorld()) continue;
            var way = other.animal.getLocation().subtract(m.animal.getLocation()).toVector().setY(0);
            double far = way.length();
            if (far > 2.5 && far < 7) m.animal.setVelocity(m.animal.getVelocity().add(way.multiply(.14 / far)));
        }
    }

    private void voice(Mount m, String sound) {
        m.animal.getWorld().playSound(m.animal.getLocation(), sound, SoundCategory.NEUTRAL, m.steed.giant() ? 1.2f : .8f,
                m.steed.pitch * (m.adult ? 1 : 1.5f) * random.nextFloat(.92f, 1.08f));
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void hurt(EntityDamageEvent event) {
        var m = mounts.get(event.getEntity().getUniqueId());
        if (m == null || event.getFinalDamage() <= 0) return;
        wardrobe.act(m.animal, "hurt");
        voice(m, m.steed.pain);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void death(EntityDeathEvent event) {
        if (mounts.containsKey(event.getEntity().getUniqueId())) wardrobe.fall(event.getEntity());
    }

    // ---------------------------------------------------------------- owners

    /** Whatever a player has claimed, tied or bred is saved with its chunk. */
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void tamed(EntityTameEvent event) {
        if (mounts.containsKey(event.getEntity().getUniqueId())) event.getEntity().setPersistent(true);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void tied(PlayerLeashEntityEvent event) {
        if (mounts.containsKey(event.getEntity().getUniqueId())) event.getEntity().setPersistent(true);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void named(io.papermc.paper.event.player.PlayerNameEntityEvent event) {
        if (mounts.containsKey(event.getEntity().getUniqueId())) event.getEntity().setPersistent(true);
    }

    /** Only one breed at a time, and the young one takes after a parent. */
    @EventHandler(ignoreCancelled = true)
    public void bred(EntityBreedEvent event) {
        var mother = mounts.get(event.getMother().getUniqueId());
        var father = mounts.get(event.getFather().getUniqueId());
        if (mother == null && father == null) return;
        if (mother == null || father == null || mother.steed != father.steed || !(event.getEntity() instanceof Animals young)) {
            event.setCancelled(true);
            return;
        }
        mark(young, mother.steed, (random.nextBoolean() ? mother : father).coat, (mother.size + father.size) / 2);
        Bukkit.getScheduler().runTask(plugin, () -> {
            if (!young.isValid()) return;
            adopt(young);
            young.setHealth(max(young));
        });
    }

    /** A wild turtle or manta takes pufferfish from a hand, as a nautilus does, and then is one. */
    public void court(Player player, LivingEntity wild) {
        var steed = Steed.of(Objects.requireNonNullElse(wardrobe.slug(wild), ""));
        var held = player.getInventory().getItemInMainHand();
        if (steed == null || !steed.swims() || !enabled() || held.getType() != Material.PUFFERFISH) return;
        if (player.getGameMode() != GameMode.CREATIVE) held.subtract();
        player.swingMainHand();
        var at = wild.getLocation();
        boolean yes = random.nextInt(3) == 0;
        at.getWorld().playSound(at, Sound.ENTITY_GENERIC_EAT, SoundCategory.NEUTRAL, 1, .8f);
        at.getWorld().spawnParticle(yes ? Particle.HEART : Particle.SMOKE, at.clone().add(0, wild.getHeight(), 0), 7, wild.getWidth() / 2, .4, wild.getWidth() / 2, .02);
        if (!yes) return;
        own(hatch(steed, at, true, wardrobe.coat(wild), wardrobe.size(wild)), player);
        wild.remove();
    }

    // ---------------------------------------------------------------- herds

    private Location water(Player player) {
        var at = player.getLocation();
        int top = at.getWorld().getSeaLevel() - 1;
        for (int tries = 0; tries < 24; tries++) {
            double angle = random.nextDouble(2 * Math.PI), far = 4 + tries * .5;
            var spot = new Location(at.getWorld(), at.getX() + Math.cos(angle) * far, top - 2, at.getZ() + Math.sin(angle) * far, at.getYaw(), 0);
            if (deep(spot) && deep(spot.clone().add(2, 0, 0)) && deep(spot.clone().add(-2, 0, 0)) && deep(spot.clone().add(0, 0, 2)) && deep(spot.clone().add(0, 0, -2))) return spot;
        }
        return null;
    }

    private static boolean deep(Location at) {
        for (int y = -1; y <= 2; y++) if (at.getBlock().getRelative(0, y, 0).getType() != Material.WATER) return false;
        return true;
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
            String looks = args.length > 2 ? coats.stream().filter(c -> c.endsWith("__" + args[2])).findFirst().orElse(coats.getFirst()) : coat(steed, spot);
            hatch(steed, spot, !(args.length > 3 && args[3].equals("baby")), looks, 1);
            return;
        }
        if (order.equals("clear")) {
            // Only wild ones. Somebody's animal is not test litter.
            for (Mount m : List.copyOf(mounts.values())) if (!m.tame()) m.animal.remove();
            return;
        }
        var near = mounts.values().stream().filter(m -> m.animal.isValid() && m.animal.getWorld() == player.getWorld())
                .min(Comparator.comparingDouble(m -> m.animal.getLocation().distanceSquared(player.getLocation()))).orElse(null);
        if (near == null || !ORDERS.contains(order)) {
            lang.send(sender, Msg.UNKNOWN_COMMAND);
            return;
        }
        switch (order) {
            case "tame" -> own(near.animal, player);
            case "saddle" -> saddle(near.animal, new ItemStack(Material.SADDLE));
            case "chest" -> {
                if (near.animal instanceof ChestedHorse pack) pack.setCarryingChest(true);
            }
            default -> {}
        }
    }

    /** The game saves a vehicle inside a leaving player's own file, so nothing needs to be done when the server stops. */
    public void stop() { mounts.clear(); }
}
