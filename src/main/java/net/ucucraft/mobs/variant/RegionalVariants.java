package net.ucucraft.mobs.variant;

import eu.northsoft.bettermob.api.BetterMobAPI;
import eu.northsoft.bettermob.api.event.mob.BetterMobSpawnEvent;
import eu.northsoft.bettermob.api.event.mob.BetterMobLoadEvent;
import kr.toxicity.model.api.BetterModel;
import net.kyori.adventure.text.Component;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.pirate.Stage;
import net.ucucraft.mobs.scaling.SpawnGuard;
import net.ucucraft.mobs.variant.Roster.Variant;
import org.bukkit.*;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.*;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.*;
import org.bukkit.event.player.PlayerBucketEntityEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.potion.PotionEffectType;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.File;
import java.util.*;
import java.util.random.RandomGenerator;

public final class RegionalVariants implements Listener, Stage {
    private record Find(Material supply, Material template, String customPattern, String profession) {}
    private final Map<String, Find> finds = new HashMap<>();
    private final MobTags tags;
    private final JavaPlugin plugin;
    private final NamespacedKey identity;
    private static final NamespacedKey ECLIPSE = new NamespacedKey("ucucraftweather", "eclipse_mob");
    private final RandomGenerator random;
    private final BetterMobAPI engine;
    private final SpawnGuard guard;
    private final Bodies bodies;
    private final Voyages voyages;
    private Roster roster;

    public RegionalVariants(JavaPlugin plugin, RandomGenerator random, MobTags tags, BetterMobAPI engine, SpawnGuard guard) {
        this.tags = tags;
        this.plugin = plugin;
        this.random = random;
        this.engine = engine;
        this.guard = guard;
        identity = new NamespacedKey(plugin, "regional_variant");
        bodies = new Bodies(plugin);
        voyages = new Voyages(plugin, random, engine, guard, bodies);
        Bukkit.getPluginManager().registerEvents(new Throws(), plugin);
    }

    public void reload() {
        File file = new File(plugin.getDataFolder(), "variants.yml");
        if (!file.exists()) plugin.saveResource("variants.yml", false);
        var yaml = YamlConfiguration.loadConfiguration(file);
        roster = new Roster(Objects.requireNonNull(plugin.getResource("roster.tsv")));
        roster.biome("mushroom_fields", "mooshroom");
        // Without a configured pack the server must supply the models some other way, so show them to everyone.
        bodies.packRequired(packConfigured(plugin.getConfig().getString("model-pack.url", ""),
                plugin.getConfig().getString("model-pack.sha1", "")));
        finds.clear();
        for (String region : yaml.getKeys(false)) {
            try {
                for (String biome : yaml.getStringList(region + ".biomes")) roster.biome(biome, region);
                String custom = yaml.getString(region + ".custom-pattern");
                Material template = custom == null
                        ? Material.valueOf(yaml.getString(region + ".trim") + "_ARMOR_TRIM_SMITHING_TEMPLATE") : Material.PAPER;
                var find = new Find(Material.valueOf(yaml.getString(region + ".supply")), template, custom,
                        yaml.getString(region + ".profession"));
                if (custom != null && custom.isBlank()) throw new IllegalArgumentException("empty custom-pattern");
                if (find.profession() == null || find.profession().isBlank()) throw new IllegalArgumentException("missing profession");
                for (Variant v : roster.byId.values()) if (v.pool().equals(region)) finds.put(v.slug(), find);
            } catch (RuntimeException invalid) {
                plugin.getLogger().warning("Invalid mob habitat " + region + " in variants.yml: " + invalid.getMessage());
            }
        }
        var missing = roster.byId.values().stream().filter(v -> !defined(v)).map(Variant::id).toList();
        if (!missing.isEmpty()) plugin.getLogger().warning("Missing or mismatched BetterMob definitions: "
                + missing.size() + " (first: " + missing.getFirst() + "). Check BetterMob/mobs/sea.yml.");
    }

    static boolean packConfigured(String url, String sha1) {
        return url.matches("https?://[^\\s]+") && sha1.matches("[a-f0-9]{40}");
    }

    private boolean installed(Variant v) {
        return defined(v) && BetterModel.modelOrNull(v.model()) != null;
    }

    private boolean defined(Variant v) {
        return engine.getMob(v.id()).filter(info -> info.type().name().equals(v.species())
                && info.modelId().isEmpty()).isPresent();
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onSpawn(CreatureSpawnEvent event) {
        if (!(event.getEntity() instanceof Mob mob)) return;
        boolean eclipse = event.getSpawnReason() == CreatureSpawnEvent.SpawnReason.CUSTOM
                && mob.getPersistentDataContainer().has(ECLIPSE, PersistentDataType.BYTE);
        if (!eclipse && event.getSpawnReason() != CreatureSpawnEvent.SpawnReason.NATURAL) return;
        String type = mob.getType().name();
        if (!roster.eligible(type) || mob.getWorld().getEnvironment() != World.Environment.NORMAL) return;
        Location at = mob.getLocation();
        var config = plugin.getConfig();
        var options = eclipse ? roster.options("solar_eclipse", type)
                : roster.event(WorldHooks.events(at), Roster.bloodMoon(mob.getWorld().getFullTime(),
                        config.getInt("blood-moon-every", 3)), type);
        if (options.isEmpty()) {
            if (eclipse || random.nextDouble() >= config.getDouble("regional-variant-chance", 0.18)) return;
            options = roster.regional(WorldHooks.region(at), at.getBlock().getBiome().getKey().toString(), type);
        } else if (random.nextDouble() >= config.getDouble("event-variant-chance", 0.65)) return;
        if (options.isEmpty()) return;
        Variant selected = Roster.pick(options, random);
        // Wait until the original spawn is accepted. Do not cancel natural spawn attempts or retry failed ones.
        Bukkit.getScheduler().runTask(plugin, () -> replace(mob, selected, eclipse));
    }

    private void replace(Mob original, Variant v, boolean eclipse) {
        if (!original.isValid() || original.isDead() || original.customName() != null || original.getVehicle() != null
                || !original.getPassengers().isEmpty() || original.isLeashed() || original.getLastDamageCause() != null
                || original instanceof Ageable age && !age.isAdult() || engine.isBetterMob(original) || !installed(v)) return;
        // Plugin spawns do not count toward the natural mob cap, so without this each swap would free a slot.
        if (bodies.near(original.getLocation(), 128) >= plugin.getConfig().getInt("variant-cap", 35)) return;
        LivingEntity next = guard.spawn(engine, v.id(), original.getLocation(), MobTags.Origin.VARIANT);
        if (next == null) return;
        next.addPotionEffects(original.getActivePotionEffects());
        if (eclipse) next.getPersistentDataContainer().set(ECLIPSE, PersistentDataType.BYTE, (byte) 1);
        original.remove();
    }

    @EventHandler
    public void onModel(BetterMobSpawnEvent event) {
        Variant v = roster.byId.get(event.getMob().id());
        if (v == null || !event.getMob().modelId().isEmpty()) return;
        var entity = event.getEntity();
        entity.getPersistentDataContainer().set(identity, PersistentDataType.STRING, v.slug());
        if (entity instanceof Enemy) {
            entity.setRemoveWhenFarAway(true);
        }
        if (entity instanceof Ageable age) age.setAdult();
        bodies.dress(entity, v);
        if (v.sea()) voyages.adopt(entity, v);
    }

    @EventHandler
    public void onLoad(BetterMobLoadEvent event) {
        Variant v = roster.byId.get(event.getMob().id());
        if (v == null || !event.getMob().modelId().isEmpty()) return;
        LivingEntity entity = event.getEntity();
        // BetterModel hides the body per viewer. An older build saved the real invisibility flag in the world.
        if (entity.isInvisible() && !entity.hasPotionEffect(PotionEffectType.INVISIBILITY)
                && v.slug().equals(entity.getPersistentDataContainer().get(identity, PersistentDataType.STRING))) {
            entity.setInvisible(false);
        }
        bodies.dress(entity, v);
        if (v.sea()) voyages.adopt(entity, v);
    }

    Bodies bodies() { return bodies; }

    @Override public LivingEntity enlist(String slug, Location at) {
        var v = roster.byId.get("sea_" + slug);
        return v == null || !installed(v) ? null : guard.spawn(engine, v.id(), at, MobTags.Origin.VARIANT);
    }
    @Override public void play(LivingEntity mob, String clip) { bodies.play(mob, clip); }
    @Override public void hold(LivingEntity mob, String clip, boolean on) { bodies.hold(mob, clip, on); }
    @Override public void carried(LivingEntity mob, double dx, double dz) { bodies.carried(mob, dx, dz); }

    /** Every 20 seconds. Wildlife and raiders that meet players on the open sea. */
    public void voyages() { voyages.encounters(roster, this::installed); }

    public void stop() { voyages.stop(); }

    private Variant variant(Entity mob) {
        String slug = mob.getPersistentDataContainer().get(identity, PersistentDataType.STRING);
        if (slug == null) return null;
        Variant v = roster.byId.get("sea_" + slug);
        return v != null ? v : engine.getMobInfo(mob).map(info -> roster.byId.get(info.id())).orElse(null);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void hit(EntityDamageByEntityEvent event) {
        if (!(event.getEntity() instanceof Player player) || event.getFinalDamage() <= 0) return;
        Entity source = event.getDamager();
        if (source instanceof Projectile shot && shot.getShooter() instanceof Entity shooter) source = shooter;
        if (source instanceof Creeper || !(source instanceof Mob)) return;
        var v = variant(source);
        if (v == null) return;
        Traits.apply(v.trait(), source.getLocation(), player);
        // Sea life and throwers animate when they strike, not when the hit lands.
        if (event.getDamager() == source && !v.sea() && !v.elemental()) bodies.strike(source);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onHurt(EntityDamageEvent event) {
        if (event.getFinalDamage() > 0 && event.getEntity() instanceof LivingEntity entity) bodies.hurt(entity);
    }

    /** Elementals reuse the stray's strafing bow AI. The arrow becomes a clump of their element. */
    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onShoot(EntityShootBowEvent event) {
        var v = variant(event.getEntity());
        if (v == null) return;
        bodies.shoot(event.getEntity());
        if (!v.elemental()) return;
        var arrow = event.getProjectile();
        event.setProjectile(Throws.launch(event.getEntity(), arrow.getLocation(), arrow.getVelocity().multiply(.8),
                new ItemStack(Throws.matter(v.slug()))));
        arrow.getWorld().playSound(arrow.getLocation(), v.trait().equals("ember") ? Sound.ENTITY_BLAZE_SHOOT
                : Sound.ENTITY_BREEZE_SHOOT, SoundCategory.HOSTILE, 1, 1.1f);
    }

    private boolean wild(Entity entity) {
        var v = variant(entity);
        return v != null && v.sea();
    }

    // The hidden animal must not be fed, tamed, ridden or scooped into a bucket.
    @EventHandler(ignoreCancelled = true)
    public void onTouch(PlayerInteractEntityEvent event) {
        if (wild(event.getRightClicked())) event.setCancelled(true);
    }

    @EventHandler(ignoreCancelled = true)
    public void onBucket(PlayerBucketEntityEvent event) {
        if (wild(event.getEntity())) event.setCancelled(true);
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void burst(EntityExplodeEvent event) {
        if (!(event.getEntity() instanceof Creeper creeper)) return;
        var v = variant(creeper);
        if (v == null) return;
        event.blockList().clear();
        Location at = event.getLocation();
        for (Player player : at.getNearbyPlayers(4)) {
            if (player.getLocation().distanceSquared(at) <= 16 && player.hasLineOfSight(creeper))
                Traits.apply(v.trait(), at, player);
        }
    }

    /** One chance per exposed player per 30 s. Daylight normally suppresses desert monsters. */
    public void patrols() {
        if (!plugin.getConfig().getBoolean("sandstorm-patrols", true)) return;
        for (Player player : Bukkit.getOnlinePlayers()) {
            var world = player.getWorld();
            if (world.getEnvironment() != World.Environment.NORMAL || !world.isDayTime()
                    || world.getDifficulty() == Difficulty.PEACEFUL || !Boolean.TRUE.equals(world.getGameRuleValue(GameRules.SPAWN_MOBS))
                    || player.getGameMode() != GameMode.SURVIVAL && player.getGameMode() != GameMode.ADVENTURE) continue;
            Location at = player.getLocation();
            if (!WorldHooks.events(at).contains("sandstorm") || at.getBlockY() < world.getHighestBlockYAt(at)
                    || random.nextDouble() >= plugin.getConfig().getDouble("event-variant-chance", .65)
                    || at.getNearbyEntitiesByType(Monster.class, 48).size() >= 8) continue;
            double angle = random.nextDouble(2 * Math.PI);
            int x = at.getBlockX() + (int) Math.round(26 * Math.cos(angle));
            int z = at.getBlockZ() + (int) Math.round(26 * Math.sin(angle));
            if (!world.isChunkLoaded(x >> 4, z >> 4)) continue;
            var ground = world.getHighestBlockAt(x, z);
            var spawn = ground.getLocation().add(.5, 1, .5);
            if (!ground.getType().isSolid() || !spawn.getBlock().getType().isAir()
                    || !spawn.clone().add(0,1,0).getBlock().getType().isAir()
                    || !world.getWorldBorder().isInside(spawn) || !spawn.getNearbyPlayers(16).isEmpty()
                    || !WorldHooks.events(spawn).contains("sandstorm")) continue;
            var pool = roster.options("sandstorm", random.nextBoolean() ? "HUSK" : "SKELETON");
            if (pool.isEmpty()) continue;
            Variant v = Roster.pick(pool, random);
            if (installed(v)) guard.spawn(engine, v.id(), spawn, MobTags.Origin.VARIANT);
        }
    }

    @EventHandler(ignoreCancelled = true)
    public void onDeath(EntityDeathEvent event) {
        var entity = event.getEntity();
        var origin = tags.origin(entity);
        bodies.death(entity);
        var v = variant(entity);
        if (v != null && (v.sea() || v.elemental())) {
            // Bones, arrows and raw cod belong to the hidden animal.
            event.getDrops().clear();
            if (v.sea() && origin != MobTags.Origin.TEST) {
                var life = SeaLife.of(v.slug());
                if (life.loot != null && random.nextDouble() < life.lootChance)
                    event.getDrops().add(new ItemStack(Material.valueOf(life.loot), life.mood.hostile() ? random.nextInt(1, 4) : 1));
                if (life == SeaLife.TIDECOIL_SERPENT) {
                    event.setDroppedExp(60);
                    if (random.nextDouble() < .2) event.getDrops().add(new ItemStack(Material.HEART_OF_THE_SEA));
                }
            }
        }
        if (entity.getKiller() == null || (origin != MobTags.Origin.NATURAL && origin != MobTags.Origin.VARIANT)) return;
        var find = finds.get(entity.getPersistentDataContainer().get(identity, PersistentDataType.STRING));
        if (find == null) return;
        double multiplier = 1.0 + Math.clamp(tags.difficulty(entity), 0, 100) / 100.0;
        double roll = random.nextDouble() / multiplier;
        var config = plugin.getConfig();
        double scroll = config.getDouble("regional-finds.scroll-chance", 0.008);
        double template = config.getDouble("regional-finds.template-chance", 0.035);
        if (roll < scroll) {
            var item = new ItemStack(Material.PAPER);
            item.editMeta(meta -> {
                String profession = find.profession();
                meta.displayName(Component.text(
                        Character.toUpperCase(profession.charAt(0)) + profession.substring(1) + " Scroll"));
                meta.setEnchantmentGlintOverride(true);
                meta.getPersistentDataContainer().set(new NamespacedKey("ucucraftskills", "scroll_class"),
                        PersistentDataType.STRING, profession);
            });
            event.getDrops().add(item);
        } else if (roll < scroll + template) {
            var item = new ItemStack(find.template());
            if (find.customPattern() != null) {
                item.editMeta(meta -> {
                    String id = find.customPattern();
                    meta.displayName(Component.text(Character.toUpperCase(id.charAt(0)) + id.substring(1) + " Template"));
                    meta.setEnchantmentGlintOverride(true);
                    meta.getPersistentDataContainer().set(new NamespacedKey("ucucraftskills", "trim_pattern"),
                            PersistentDataType.STRING, id);
                });
            }
            event.getDrops().add(item);
        } else if (roll < scroll + template + config.getDouble("regional-finds.supply-chance", 0.12)) {
            event.getDrops().add(new ItemStack(find.supply(), random.nextInt(1, 4)));
        }
    }

}
