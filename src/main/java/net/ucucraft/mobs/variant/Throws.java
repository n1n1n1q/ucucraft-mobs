package net.ucucraft.mobs.variant;

import org.bukkit.*;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Snowball;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.ProjectileHitEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.util.Vector;

/** Clumps of sand, ice or embers. A hit deals the thrower's attack damage, so difficulty scaling applies. */
final class Throws implements Listener {
    private static final String TAG = "ucm_throw";

    static Snowball launch(LivingEntity shooter, Location from, Vector velocity, ItemStack look) {
        return from.getWorld().spawn(from, Snowball.class, ball -> {
            ball.setShooter(shooter);
            ball.setItem(look);
            ball.setVelocity(velocity);
            ball.setPersistent(false);
            ball.addScoreboardTag(TAG);
        });
    }

    static Material matter(String slug) {
        return switch (slug) {
            case "dune_zephyr" -> Material.SAND;
            case "simoom" -> Material.SANDSTONE;
            case "gale_sprite" -> Material.WIND_CHARGE;
            case "petal_zephyr" -> Material.PINK_PETALS;
            case "rime_sprite" -> Material.PACKED_ICE;
            case "cinder_wraith" -> Material.MAGMA_BLOCK;
            case "mirage_flame" -> Material.FIRE_CHARGE;
            case "spindrift" -> Material.PRISMARINE_SHARD;
            case "aurora_veil" -> Material.AMETHYST_SHARD;
            default -> Material.SNOWBALL;
        };
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onHit(ProjectileHitEvent event) {
        if (!(event.getEntity() instanceof Snowball ball) || !ball.getScoreboardTags().contains(TAG)) return;
        ball.getWorld().spawnParticle(Particle.ITEM, ball.getLocation(), 14, .15, .15, .15, .08, ball.getItem());
        if (event.getHitEntity() instanceof LivingEntity victim && ball.getShooter() instanceof LivingEntity shooter && victim != shooter) {
            var power = shooter.getAttribute(Attribute.ATTACK_DAMAGE);
            victim.damage(power == null ? 3 : power.getValue(), shooter);
        }
    }
}
