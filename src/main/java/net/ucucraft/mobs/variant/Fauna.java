package net.ucucraft.mobs.variant;

import eu.northsoft.bettermob.api.BetterMobAPI;
import kr.toxicity.model.api.BetterModel;
import net.ucucraft.mobs.variant.Roster.Variant;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.CreatureSpawnEvent.SpawnReason;
import org.bukkit.event.entity.EntityBreedEvent;
import org.bukkit.event.world.ChunkLoadEvent;
import org.bukkit.event.world.ChunkUnloadEvent;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.*;
import java.util.random.RandomGenerator;

/** Save the coat on the animal. Only the models in sight need a tracker. */
final class Fauna implements Listener {
    private record HerdMember(Animals animal, Variant variant) {}
    private record Land(UUID world, long chunk) {
        Land(Chunk chunk) { this(chunk.getWorld().getUID(), chunk.getChunkKey()); }
    }

    private final JavaPlugin plugin;
    private final Bodies bodies;
    private final BetterMobAPI engine;
    private final RandomGenerator random;
    private final NamespacedKey identity;
    private final Temper temper;
    private final Set<Land> fresh = new HashSet<>();
    private final Set<UUID> pending = new HashSet<>();
    private final Map<UUID, HerdMember> herd = new LinkedHashMap<>();
    private Roster roster;
    private int cap;
    private double chance;

    Fauna(JavaPlugin plugin, Bodies bodies, BetterMobAPI engine, RandomGenerator random, NamespacedKey identity) {
        this.plugin = plugin;
        this.bodies = bodies;
        this.engine = engine;
        this.random = random;
        this.identity = identity;
        temper = new Temper(plugin, bodies);
        Bukkit.getPluginManager().registerEvents(this, plugin);
        Bukkit.getScheduler().runTaskTimer(plugin, this::outfit, 1, 20);
    }

    void reload(Roster roster) {
        this.roster = roster;
        chance = plugin.getConfig().getDouble("fauna-variant-chance", .6);
        cap = plugin.getConfig().getInt("fauna-cap", 16);
        temper.enabled = plugin.getConfig().getBoolean("special-moves", true);
    }

    // Some generators deliver the first herd with the chunk instead of firing CHUNK_GEN.
    @EventHandler public void load(ChunkLoadEvent event) {
        if (event.isNewChunk()) fresh.add(new Land(event.getChunk()));
    }
    @EventHandler public void unload(ChunkUnloadEvent event) { fresh.remove(new Land(event.getChunk())); }
    boolean generated(Chunk chunk) { return fresh.remove(new Land(chunk)); }

    void generated(Animals animal) {
        SpawnReason reason = animal.getEntitySpawnReason();
        spawn(animal, reason == SpawnReason.DEFAULT ? SpawnReason.NATURAL : reason);
    }

    static boolean natural(SpawnReason reason) {
        return reason == SpawnReason.NATURAL || reason.name().equals("CHUNK_GEN");
    }

    void spawn(Animals animal, SpawnReason reason) {
        if (!natural(reason) || animal.getWorld().getEnvironment() != World.Environment.NORMAL
                || !pending.add(animal.getUniqueId())) return;
        Bukkit.getScheduler().runTask(plugin, () -> {
            pending.remove(animal.getUniqueId());
            if (!available(animal) || animal instanceof Tameable pet && pet.isTamed()
                    || animal.getLastDamageCause() != null || !(random.nextDouble() < chance)) return;
            Location at = animal.getLocation();
            var choices = roster.fauna(WorldHooks.region(at), at.getBlock().getBiome().getKey().toString(), animal.getType().name());
            if (!choices.isEmpty()) save(animal, Roster.pick(choices, random));
        });
    }

    private boolean available(Animals animal) {
        return animal.isValid() && !animal.isDead() && animal.customName() == null && !animal.isLeashed()
                && !animal.isInsideVehicle() && animal.getPassengers().isEmpty() && !animal.fromMobSpawner()
                && !(animal instanceof Pig pig && pig.hasSaddle()) && !engine.isBetterMob(animal)
                && !animal.getPersistentDataContainer().has(identity);
    }

    private Variant parent(LivingEntity entity) {
        String slug = entity.getPersistentDataContainer().get(identity, PersistentDataType.STRING);
        return slug == null || engine.isBetterMob(entity) ? null : roster.byId.get("sea_" + slug);
    }

    static Variant inherit(Variant mother, Variant father, String type, boolean first) {
        if (mother != null && (!mother.fauna() || !mother.species().equals(type))) mother = null;
        if (father != null && (!father.fauna() || !father.species().equals(type))) father = null;
        return mother == null ? father : father == null || first ? mother : father;
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void birth(EntityBreedEvent event) {
        if (!(event.getEntity() instanceof Animals child) || !roster.animal(child.getType().name())) return;
        var coat = inherit(parent(event.getMother()), parent(event.getFather()), child.getType().name(), random.nextBoolean());
        if (coat != null) Bukkit.getScheduler().runTask(plugin, () -> {
            if (available(child)) save(child, coat);
        });
    }

    private void save(Animals animal, Variant v) {
        if (BetterModel.modelOrNull(v.model()) == null || engine.getMob(v.id()).filter(info ->
                info.type().name().equals(v.species()) && info.modelId().isEmpty()).isEmpty()) return;
        animal.getPersistentDataContainer().set(identity, PersistentDataType.STRING, v.slug());
        restore(animal, v);
    }

    void restore(Animals animal, Variant v) {
        if (v.species().equals(animal.getType().name())) herd.put(animal.getUniqueId(), new HerdMember(animal, v));
    }

    void show(Animals animal, Variant v) { temper.watch(animal, v); }

    /** Reserve a place with every nearby viewer, even when two farms come into range together. */
    static boolean room(Collection<UUID> viewers, Map<UUID, Integer> counts, int cap) {
        if (viewers.isEmpty()) return false;
        for (UUID id : viewers) if (counts.getOrDefault(id, 0) >= cap) return false;
        for (UUID id : viewers) counts.merge(id, 1, Integer::sum);
        return true;
    }

    private void outfit() {
        Map<UUID, Integer> counts = new HashMap<>();
        Map<UUID, Location> players = new HashMap<>();
        for (Player p : Bukkit.getOnlinePlayers()) players.put(p.getUniqueId(), p.getLocation());
        List<UUID> viewers = new ArrayList<>();
        for (var it = herd.values().iterator(); it.hasNext();) {
            var member = it.next();
            Animals animal = member.animal;
            if (!animal.isValid() || animal.isDead()) {
                it.remove();
                continue;
            }
            Location at = animal.getLocation();
            viewers.clear();
            for (var p : players.entrySet()) if (at.getWorld() == p.getValue().getWorld()
                    && at.distanceSquared(p.getValue()) <= 96*96) viewers.add(p.getKey());
            if (!room(viewers, counts, cap)) {
                bodies.shed(animal, member.variant);
            } else if (!bodies.wearing(animal) && bodies.dress(animal, member.variant)) {
                show(animal, member.variant);
                bodies.arrive(animal);
            }
        }
    }

    void stop() {
        for (var member : herd.values()) if (member.animal.isValid()) bodies.shed(member.animal, member.variant);
        herd.clear();
    }
}
