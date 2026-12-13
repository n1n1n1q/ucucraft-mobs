package net.ucucraft.mobs.variant;

import org.bukkit.*;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.LivingEntity;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;

/** Dust, splashes and sound around a mob's spawn clip. The style names match art/arrivals.py. */
final class Arrivals {
    private static final int PULSE = 3;

    private Arrivals() {}

    static void play(JavaPlugin plugin, LivingEntity mob, String style, String trait, int ticks) {
        // Most natural spawns happen where nobody is looking.
        if (mob.getLocation().getNearbyPlayers(48).isEmpty()) return;
        new BukkitRunnable() {
            int age;
            @Override public void run() {
                if (age >= ticks || !mob.isValid()) {
                    cancel();
                    return;
                }
                pulse(mob, style, trait, age, (double) age / ticks);
                age += PULSE;
            }
        }.runTaskTimer(plugin, 0, PULSE);
    }

    private static void pulse(LivingEntity mob, String style, String trait, int age, double t) {
        Location feet = mob.getLocation();
        World world = feet.getWorld();
        double wide = mob.getWidth() * .4, tall = mob.getHeight();
        Location middle = feet.clone().add(0, tall / 2, 0);
        boolean first = age == 0;
        switch (style) {
            case "dig", "sprout", "burst", "slither" -> {
                BlockData ground = ground(feet);
                if (t < .75) world.spawnParticle(Particle.BLOCK, feet, style.equals("burst") && t < .3 ? 24 : 9, wide, .08, wide, .1, ground);
                if (age % (2 * PULSE) == 0 && t < .6) sound(feet, ground.getSoundGroup().getBreakSound(), .5f, .7f);
            }
            case "whirl" -> {
                world.spawnParticle(Particle.FALLING_DUST, middle, 10, wide * 1.6, tall * .3, wide * 1.6, 0, Material.SAND.createBlockData());
                if (first) sound(feet, Sound.ENTITY_BREEZE_WHIRL, .4f, .8f);
            }
            case "gather" -> {
                if (t < .7) world.spawnParticle(Particle.BLOCK, feet.clone().add(0, tall * t, 0), 5, wide, .1, wide, .05, Material.BONE_BLOCK.createBlockData());
                if (age % (2 * PULSE) == 0) sound(feet, t < .7 ? Sound.ENTITY_SKELETON_STEP : Sound.BLOCK_BONE_BLOCK_PLACE, .6f, .8f + (float) t * .5f);
            }
            case "thread" -> {
                world.spawnParticle(Particle.BLOCK, feet.clone().add(0, 1 + 3 * (1 - t), 0), 2, .05, .8, .05, 0, Material.COBWEB.createBlockData());
                if (first) sound(feet, Sound.BLOCK_COBWEB_PLACE, .7f, .8f);
                if (hit(age, t, .7)) sound(feet, Sound.ENTITY_SPIDER_STEP, .7f, .7f);
            }
            case "swirl" -> {
                world.spawnParticle(matter(trait), middle, 8, wide * 1.8, tall * .35, wide * 1.8, .02);
                if (first) sound(feet, trait.equals("ember") ? Sound.ENTITY_BLAZE_SHOOT : Sound.ENTITY_BREEZE_SLIDE, .4f, .8f);
            }
            case "shade" -> {
                world.spawnParticle(Particle.SQUID_INK, middle, 4, wide, tall * .3, wide, .02);
                world.spawnParticle(Particle.SMOKE, feet, 8, wide * 1.4, .1, wide * 1.4, .02);
                if (first) sound(feet, Sound.ENTITY_ILLUSIONER_MIRROR_MOVE, .4f, .6f);
            }
            case "drift" -> {
                world.spawnParticle(Particle.END_ROD, middle.clone().add(0, 2 * (1 - t), 0), 3, wide, tall * .3, wide, .01);
                if (first) sound(feet, Sound.BLOCK_AMETHYST_BLOCK_RESONATE, .7f, .9f);
            }
            case "crash" -> {
                if (t < .3) world.spawnParticle(Particle.FLAME, feet.clone().add(0, 5 * (1 - t / .3), 0), 12, .15, .6, .15, .02);
                if (hit(age, t, .3)) {
                    world.spawnParticle(Particle.EXPLOSION, feet, 1);
                    world.spawnParticle(Particle.BLOCK, feet, 30, wide * 2, .1, wide * 2, .2, ground(feet));
                    sound(feet, Sound.ENTITY_GENERIC_EXPLODE, .5f, 1.3f);
                }
                if (t > .3) world.spawnParticle(Particle.CAMPFIRE_COSY_SMOKE, feet, 1, wide, .1, wide, .01);
            }
            case "tide" -> {
                world.spawnParticle(mob.isInWater() ? Particle.BUBBLE : Particle.SPLASH, feet.clone().add(0, .2, 0), 14, wide * 1.4, .1, wide * 1.4, .1);
                world.spawnParticle(Particle.FALLING_WATER, middle, 4, wide, tall * .3, wide, 0);
                if (first) sound(feet, Sound.ENTITY_DROWNED_SWIM, .6f, .7f);
            }
            case "surface", "bloom" -> {
                world.spawnParticle(Particle.BUBBLE, middle, 12, wide, tall * .3, wide, .1);
                if (first && style.equals("surface")) sound(feet, Sound.ENTITY_PLAYER_SPLASH, .5f, .8f);
            }
            case "vault", "swoop" -> {
                if (first) {
                    world.spawnParticle(Particle.POOF, feet, 8, wide, .1, wide, .03);
                    sound(feet, style.equals("vault") ? Sound.ENTITY_PLAYER_ATTACK_SWEEP : Sound.ENTITY_PARROT_FLY, .5f, .8f);
                }
            }
            case "warp" -> {
                world.spawnParticle(Particle.PORTAL, middle, 24, wide, tall * .35, wide, .5);
                if (first) sound(feet, Sound.ENTITY_ENDERMAN_TELEPORT, .5f, .9f);
            }
            default -> {}
        }
    }

    /** True on the one pulse that crosses this share of the clip. */
    private static boolean hit(int age, double t, double at) {
        return t >= at && t - (age == 0 ? 1 : t * PULSE / age) < at;
    }

    private static Particle matter(String trait) {
        return switch (trait) {
            case "ember" -> Particle.FLAME;
            case "frost", "slow" -> Particle.SNOWFLAKE;
            case "mark" -> Particle.END_ROD;
            case "spore" -> Particle.SPORE_BLOSSOM_AIR;
            default -> Particle.CLOUD;
        };
    }

    private static BlockData ground(Location feet) {
        var below = feet.clone().subtract(0, .2, 0).getBlock();
        return below.getType().isSolid() ? below.getBlockData() : Material.DIRT.createBlockData();
    }

    private static void sound(Location at, Sound sound, float volume, float pitch) {
        at.getWorld().playSound(at, sound, SoundCategory.HOSTILE, volume, pitch);
    }
}
