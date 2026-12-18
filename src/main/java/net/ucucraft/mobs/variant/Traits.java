package net.ucucraft.mobs.variant;

import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.entity.Player;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;

final class Traits {
    static void apply(String trait, Location source, Player player) {
        if (player.isDead() || player.getGameMode() == GameMode.CREATIVE
                || player.getGameMode() == GameMode.SPECTATOR) return;
        switch (trait) {
            case "root" -> player.addPotionEffect(new PotionEffect(PotionEffectType.SLOWNESS, 20, 2));
            case "slow" -> player.addPotionEffect(new PotionEffect(PotionEffectType.SLOWNESS, 60, 0));
            case "mark" -> player.addPotionEffect(new PotionEffect(PotionEffectType.GLOWING, 120, 0));
            case "hush" -> player.addPotionEffect(new PotionEffect(PotionEffectType.DARKNESS, 60, 0));
            case "dust" -> player.addPotionEffect(new PotionEffect(PotionEffectType.BLINDNESS, 40, 0));
            case "drain" -> player.addPotionEffect(new PotionEffect(PotionEffectType.WEAKNESS, 80, 0));
            case "spore" -> player.addPotionEffect(new PotionEffect(PotionEffectType.POISON, 60, 0));
            case "ember" -> player.setFireTicks(Math.max(40, player.getFireTicks()));
            case "frost" -> {
                player.setFreezeTicks(Math.max(player.getFreezeTicks(), player.getMaxFreezeTicks() - 10));
                player.addPotionEffect(new PotionEffect(PotionEffectType.SLOWNESS, 40, 0));
            }
            case "gust" -> {
                var direction = player.getLocation().toVector().subtract(source.toVector()).setY(0);
                if (direction.lengthSquared() > 0.001) direction.normalize().multiply(0.6);
                player.setVelocity(direction.setY(0.25));
            }
        }
    }
}
