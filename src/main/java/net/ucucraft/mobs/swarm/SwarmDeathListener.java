package net.ucucraft.mobs.swarm;

import org.bukkit.event.entity.EntityDeathEvent;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.reward.RewardService;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;

/** Hands out a swarm mob's reward table to its killer when it dies. */
public final class SwarmDeathListener implements Listener {

    private final MobTags tags;
    private final RewardService rewards;

    public SwarmDeathListener(MobTags tags, RewardService rewards) {
        this.tags = tags;
        this.rewards = rewards;
    }

    @EventHandler(ignoreCancelled = true)
    public void onDeath(EntityDeathEvent event) {
        String table = tags.rewardTable(event.getEntity());
        if (table == null) {
            return;
        }
        Player killer = event.getEntity().getKiller();
        if (killer != null) rewards.give(table, event.getEntity().getLocation(), killer, tags.difficulty(event.getEntity()));
    }
}
