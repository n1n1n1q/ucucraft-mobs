package net.ucucraft.mobs.scaling;

import net.ucucraft.mobs.difficulty.DifficultyService;
import net.ucucraft.mobs.mob.MobTags;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityTargetLivingEntityEvent;

/**
 * Cancels targeting when a scaled mob's local difficulty outruns the targeted player's own score by
 * more than the configured gap, so heavily out-scaled players are left alone by nearby elite mobs.
 */
public final class IgnoreTargetListener implements Listener {

    private final DifficultyService difficulty;
    private final MobTags tags;

    public IgnoreTargetListener(DifficultyService difficulty, MobTags tags) {
        this.difficulty = difficulty;
        this.tags = tags;
    }

    @EventHandler(ignoreCancelled = true)
    public void onTarget(EntityTargetLivingEntityEvent event) {
        if (!(event.getTarget() instanceof Player player)) {
            return;
        }
        double local = tags.difficulty(event.getEntity());
        if (local >= 0 && difficulty.shouldIgnore(player, local)) {
            event.setCancelled(true);
            event.setTarget(null);
        }
    }
}
